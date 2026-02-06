from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.utils import timezone
from django.shortcuts import get_object_or_404
from decimal import Decimal
from .models import Payment, Refund, PaymentGateway
from . import serializers
from reservations.models import Reservation


class PaymentViewSet(viewsets.ModelViewSet):
    """Payment management viewset"""

    queryset = Payment.objects.all()
    serializer_class = serializers.PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['reservation', 'customer', 'status', 'gateway', 'payment_type']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Customers can only see their own payments
        if user.is_customer:
            queryset = queryset.filter(customer=user)
        # Cafe admins can only see payments for their cafe's reservations
        elif user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(reservation__cafe=user.cafe)

        return queryset

    @action(detail=True, methods=['post'])
    def process_payment(self, request, pk=None):
        """Process a payment (simulate gateway interaction)"""
        payment = self.get_object()

        if payment.status != Payment.PaymentStatus.PENDING:
            return Response(
                {'error': 'Payment is not in pending status'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Simulate payment processing
        gateway_response = {
            'transaction_id': f'txn_{payment.id}_{timezone.now().timestamp()}',
            'status': 'success',
            'processed_at': timezone.now().isoformat()
        }

        payment.status = Payment.PaymentStatus.COMPLETED
        payment.gateway_transaction_id = gateway_response['transaction_id']
        payment.gateway_response = gateway_response
        payment.completed_at = timezone.now()
        payment.save()

        # Update reservation deposit status if it's a deposit payment
        if payment.payment_type == Payment.PaymentType.DEPOSIT:
            payment.reservation.deposit_paid = True
            payment.reservation.save()

        serializer = self.get_serializer(payment)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cancel_payment(self, request, pk=None):
        """Cancel a pending payment"""
        payment = self.get_object()

        if payment.status != Payment.PaymentStatus.PENDING:
            return Response(
                {'error': 'Only pending payments can be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment.status = Payment.PaymentStatus.CANCELLED
        payment.save()

        serializer = self.get_serializer(payment)
        return Response(serializer.data)


class RefundViewSet(viewsets.ModelViewSet):
    """Refund management viewset"""

    queryset = Refund.objects.all()
    serializer_class = serializers.RefundSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['original_payment', 'status']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Cafe admins can only see refunds for their cafe's payments
        if user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(original_payment__reservation__cafe=user.cafe)

        return queryset

    def perform_create(self, serializer):
        """Ensure only cafe admins can create refunds for their cafe"""
        user = self.request.user
        original_payment = serializer.validated_data['original_payment']

        if user.is_cafe_admin and user.cafe == original_payment.reservation.cafe:
            serializer.save(processed_by=user)
        else:
            raise permissions.PermissionDenied(
                "You can only process refunds for your cafe's payments"
            )

    @action(detail=True, methods=['post'])
    def process_refund(self, request, pk=None):
        """Process a refund"""
        refund = self.get_object()

        if refund.status != Refund.RefundStatus.PENDING:
            return Response(
                {'error': 'Refund is not in pending status'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Simulate refund processing
        gateway_response = {
            'refund_transaction_id': f'refund_{refund.id}_{timezone.now().timestamp()}',
            'status': 'success',
            'processed_at': timezone.now().isoformat()
        }

        refund.status = Refund.RefundStatus.COMPLETED
        refund.gateway_refund_id = gateway_response['refund_transaction_id']
        refund.gateway_response = gateway_response
        refund.completed_at = timezone.now()
        refund.save()

        serializer = self.get_serializer(refund)
        return Response(serializer.data)


class PaymentGatewayViewSet(viewsets.ModelViewSet):
    """Payment gateway management viewset"""

    queryset = PaymentGateway.objects.all()
    serializer_class = serializers.PaymentGatewaySerializer
    permission_classes = [permissions.IsAdminUser]

    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """Toggle gateway active status"""
        gateway = self.get_object()
        gateway.is_active = not gateway.is_active
        gateway.save()

        serializer = self.get_serializer(gateway)
        return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_reservation_payment(request):
    """Create a payment for a reservation"""

    reservation_id = request.data.get('reservation_id')
    payment_type = request.data.get('payment_type', Payment.PaymentType.DEPOSIT)
    amount = request.data.get('amount')

    if not reservation_id:
        return Response(
            {'error': 'Reservation ID is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        reservation = Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        return Response(
            {'error': 'Reservation not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Check permissions
    user = request.user
    if user.is_customer and reservation.customer != user:
        return Response(
            {'error': 'You can only create payments for your own reservations'},
            status=status.HTTP_403_FORBIDDEN
        )
    elif user.is_cafe_admin and user.cafe != reservation.cafe:
        return Response(
            {'error': 'You can only create payments for your cafe\'s reservations'},
            status=status.HTTP_403_FORBIDDEN
        )

    # Validate payment type and amount
    if payment_type == Payment.PaymentType.DEPOSIT:
        if amount and Decimal(str(amount)) != reservation.deposit_amount:
            return Response(
                {'error': f'Deposit amount must be {reservation.deposit_amount}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        amount = reservation.deposit_amount
    elif payment_type == Payment.PaymentType.FULL_PAYMENT:
        if not amount:
            return Response(
                {'error': 'Amount is required for full payment'},
                status=status.HTTP_400_BAD_REQUEST
            )

    # Get active payment gateway
    try:
        gateway = PaymentGateway.objects.get(is_active=True, test_mode=True)  # Use test mode for now
    except PaymentGateway.DoesNotExist:
        return Response(
            {'error': 'No active payment gateway available'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Create payment
    with transaction.atomic():
        payment = Payment.objects.create(
            reservation=reservation,
            customer=reservation.customer,
            amount=amount,
            payment_type=payment_type,
            gateway=gateway.name,
            status=Payment.PaymentStatus.PENDING
        )

    serializer = serializers.PaymentSerializer(payment)
    return Response(serializer.data, status=status.HTTP_201_CREATED)