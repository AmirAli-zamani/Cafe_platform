from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from .models import Payment, Refund, PaymentGateway


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for Payment model"""

    reservation_info = serializers.CharField(source='reservation.__str__', read_only=True)
    customer_name = serializers.CharField(source='customer.get_full_name', read_only=True)
    formatted_amount = serializers.SerializerMethodField()
    can_refund = serializers.BooleanField(read_only=True)

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['gateway_transaction_id', 'gateway_response', 'completed_at']

    def get_formatted_amount(self, obj):
        return f"${obj.amount}"

    def validate_amount(self, value):
        """Ensure amount is positive"""
        if value <= 0:
            raise serializers.ValidationError(_("Amount must be greater than zero."))
        return value

    def validate(self, attrs):
        """Validate payment data"""
        reservation = attrs.get('reservation')
        payment_type = attrs.get('payment_type', Payment.PaymentType.DEPOSIT)

        if reservation:
            if payment_type == Payment.PaymentType.DEPOSIT:
                # For deposits, amount should match reservation deposit amount
                expected_amount = reservation.deposit_amount
                if 'amount' in attrs and attrs['amount'] != expected_amount:
                    raise serializers.ValidationError({
                        'amount': _(f"Deposit amount must be {expected_amount}")
                    })
                attrs['amount'] = expected_amount

        return attrs


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payments"""

    class Meta:
        model = Payment
        fields = ['reservation', 'amount', 'payment_type', 'gateway']

    def validate_reservation(self, value):
        """Ensure reservation exists and is in valid state"""
        if value.status not in [value.ReservationStatus.PENDING, value.ReservationStatus.CONFIRMED]:
            raise serializers.ValidationError(_("Can only create payments for pending or confirmed reservations."))
        return value


class RefundSerializer(serializers.ModelSerializer):
    """Serializer for Refund model"""

    original_payment_info = serializers.CharField(source='original_payment.__str__', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)

    class Meta:
        model = Refund
        fields = '__all__'
        read_only_fields = ['gateway_refund_id', 'gateway_response', 'completed_at', 'processed_by']

    def validate_amount(self, value):
        """Ensure refund amount is positive and not greater than original payment"""
        if value <= 0:
            raise serializers.ValidationError(_("Refund amount must be greater than zero."))

        original_payment = self.initial_data.get('original_payment')
        if original_payment:
            try:
                payment = Payment.objects.get(id=original_payment)
                if value > payment.amount:
                    raise serializers.ValidationError(_("Refund amount cannot exceed original payment amount."))
            except Payment.DoesNotExist:
                raise serializers.ValidationError(_("Original payment not found."))

        return value

    def validate(self, attrs):
        """Validate refund data"""
        original_payment = attrs.get('original_payment')
        if original_payment and original_payment.status != Payment.PaymentStatus.COMPLETED:
            raise serializers.ValidationError(_("Can only refund completed payments."))

        return attrs


class RefundCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating refunds"""

    class Meta:
        model = Refund
        fields = ['original_payment', 'amount', 'reason']

    def validate_original_payment(self, value):
        """Ensure payment can be refunded"""
        if not value.can_refund:
            raise serializers.ValidationError(_("This payment cannot be refunded."))
        return value


class PaymentGatewaySerializer(serializers.ModelSerializer):
    """Serializer for PaymentGateway model"""

    class Meta:
        model = PaymentGateway
        fields = '__all__'
        extra_kwargs = {
            'api_key': {'write_only': True},
            'api_secret': {'write_only': True},
            'webhook_secret': {'write_only': True},
        }

    def validate_supported_currencies(self, value):
        """Ensure supported currencies is a list"""
        if not isinstance(value, list):
            raise serializers.ValidationError(_("Supported currencies must be a list."))
        return value


class PaymentStatsSerializer(serializers.Serializer):
    """Serializer for payment statistics"""

    total_payments = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    successful_payments = serializers.IntegerField()
    pending_payments = serializers.IntegerField()
    failed_payments = serializers.IntegerField()
    refunded_amount = serializers.DecimalField(max_digits=12, decimal_places=2)