from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction, models
from django.utils import timezone
from django.shortcuts import get_object_or_404
from datetime import datetime, time, timedelta
from .models import Reservation, Waitlist, ReservationNote
from . import serializers
from cafes.models import Cafe, Table, WorkingHours, Holiday
from accounts.models import User


class ReservationViewSet(viewsets.ModelViewSet):
    """Reservation management viewset"""

    queryset = Reservation.objects.all()
    serializer_class = serializers.ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'customer', 'status', 'reservation_date', 'table']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Customers can only see their own reservations
        if user.is_customer:
            queryset = queryset.filter(customer=user)
        # Cafe admins can only see reservations for their cafe
        elif user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(cafe=user.cafe)

        return queryset

    def perform_create(self, serializer):
        """Ensure customers can only create reservations for themselves"""
        user = self.request.user
        if user.is_customer:
            serializer.save(customer=user)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm a pending reservation"""
        reservation = self.get_object()

        if reservation.status != Reservation.ReservationStatus.PENDING:
            return Response(
                {'error': 'Only pending reservations can be confirmed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        reservation.status = Reservation.ReservationStatus.CONFIRMED
        reservation.save()

        serializer = self.get_serializer(reservation)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a reservation"""
        reservation = self.get_object()

        if not reservation.can_cancel:
            return Response(
                {'error': 'Reservation cannot be cancelled at this time'},
                status=status.HTTP_400_BAD_REQUEST
            )

        reservation.status = Reservation.ReservationStatus.CANCELLED
        reservation.save()

        serializer = self.get_serializer(reservation)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark reservation as completed"""
        reservation = self.get_object()

        if reservation.status != Reservation.ReservationStatus.CONFIRMED:
            return Response(
                {'error': 'Only confirmed reservations can be completed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        reservation.status = Reservation.ReservationStatus.COMPLETED
        reservation.save()

        serializer = self.get_serializer(reservation)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Add a note to reservation"""
        reservation = self.get_object()
        note_text = request.data.get('note')
        is_internal = request.data.get('is_internal', True)

        if not note_text:
            return Response(
                {'error': 'Note text is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        note = ReservationNote.objects.create(
            reservation=reservation,
            author=request.user,
            note=note_text,
            is_internal=is_internal
        )

        serializer = serializers.ReservationNoteSerializer(note)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WaitlistViewSet(viewsets.ModelViewSet):
    """Waitlist management viewset"""

    queryset = Waitlist.objects.all()
    serializer_class = serializers.WaitlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'is_active']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Cafe admins can only see waitlist for their cafe
        if user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(cafe=user.cafe)

        return queryset

    @action(detail=True, methods=['post'])
    def notify(self, request, pk=None):
        """Mark waitlist entry as notified"""
        waitlist_entry = self.get_object()
        waitlist_entry.notified_at = timezone.now()
        waitlist_entry.save()

        serializer = self.get_serializer(waitlist_entry)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def convert_to_reservation(self, request, pk=None):
        """Convert waitlist entry to reservation"""
        waitlist_entry = self.get_object()
        table_id = request.data.get('table_id')

        if not table_id:
            return Response(
                {'error': 'Table ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            table = Table.objects.get(id=table_id, cafe=waitlist_entry.cafe)
        except Table.DoesNotExist:
            return Response(
                {'error': 'Table not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check if table is available
        if not self._is_table_available(
            table,
            waitlist_entry.preferred_date,
            waitlist_entry.preferred_time,
            waitlist_entry.flexibility_hours
        ):
            return Response(
                {'error': 'Table is not available at requested time'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create reservation
        with transaction.atomic():
            reservation = Reservation.objects.create(
                cafe=waitlist_entry.cafe,
                customer=waitlist_entry.customer,
                table=table,
                reservation_date=waitlist_entry.preferred_date,
                reservation_time=waitlist_entry.preferred_time,
                number_of_guests=waitlist_entry.number_of_guests,
                customer_name=waitlist_entry.customer_name,
                customer_phone=waitlist_entry.customer_phone,
                customer_email=waitlist_entry.customer_email,
                special_requests=waitlist_entry.special_requests,
                status=Reservation.ReservationStatus.CONFIRMED
            )

            # Deactivate waitlist entry
            waitlist_entry.is_active = False
            waitlist_entry.save()

        serializer = serializers.ReservationSerializer(reservation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _is_table_available(self, table, date, time, flexibility_hours):
        """Check if table is available within flexibility window"""
        start_time = datetime.combine(date, time)
        end_time = start_time + timedelta(hours=flexibility_hours)

        # Check for conflicting reservations
        conflicts = Reservation.objects.filter(
            table=table,
            reservation_date=date,
            status__in=[Reservation.ReservationStatus.PENDING, Reservation.ReservationStatus.CONFIRMED]
        ).exclude(
            # Exclude reservations that end before our start or start after our end
            models.Q(reservation_time__lt=start_time.time()) &
            models.Q(reservation_time__lt=(start_time + timedelta(hours=2)).time()) |
            models.Q(reservation_time__gt=end_time.time())
        )

        return not conflicts.exists()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_reservation(request):
    """Create a new reservation with availability check"""

    cafe_id = request.data.get('cafe_id')
    table_id = request.data.get('table_id')
    reservation_date = request.data.get('reservation_date')
    reservation_time = request.data.get('reservation_time')
    number_of_guests = request.data.get('number_of_guests')
    duration_hours = request.data.get('duration_hours', 2)

    if not all([cafe_id, table_id, reservation_date, reservation_time, number_of_guests]):
        return Response(
            {'error': 'All fields are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        cafe = get_object_or_404(Cafe, id=cafe_id)
        table = get_object_or_404(Table, id=table_id, cafe=cafe)
    except:
        return Response(
            {'error': 'Invalid cafe or table'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Check if user can create reservation
    user = request.user
    if user.is_customer:
        customer = user
    elif user.is_cafe_admin and user.cafe == cafe:
        # Cafe admin creating for a customer
        customer_id = request.data.get('customer_id')
        if customer_id:
            try:
                customer = User.objects.get(id=customer_id, role=User.Role.CUSTOMER)
            except User.DoesNotExist:
                return Response(
                    {'error': 'Customer not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            return Response(
                {'error': 'Customer ID required for cafe admin'},
                status=status.HTTP_400_BAD_REQUEST
            )
    else:
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )

    # Validate availability
    if not check_table_availability(table, reservation_date, reservation_time, duration_hours):
        # Add to waitlist instead
        waitlist_entry = Waitlist.objects.create(
            cafe=cafe,
            customer=customer,
            preferred_date=reservation_date,
            preferred_time=reservation_time,
            number_of_guests=number_of_guests,
            customer_name=request.data.get('customer_name', customer.get_full_name()),
            customer_phone=request.data.get('customer_phone', customer.phone_number or ''),
            customer_email=request.data.get('customer_email', customer.email),
            special_requests=request.data.get('special_requests', ''),
        )

        return Response({
            'message': 'Table not available, added to waitlist',
            'waitlist_entry': serializers.WaitlistSerializer(waitlist_entry).data
        }, status=status.HTTP_202_ACCEPTED)

    # Create reservation
    with transaction.atomic():
        reservation = Reservation.objects.create(
            cafe=cafe,
            customer=customer,
            table=table,
            reservation_date=reservation_date,
            reservation_time=reservation_time,
            duration_hours=duration_hours,
            number_of_guests=number_of_guests,
            customer_name=request.data.get('customer_name', customer.get_full_name()),
            customer_phone=request.data.get('customer_phone', customer.phone_number or ''),
            customer_email=request.data.get('customer_email', customer.email),
            special_requests=request.data.get('special_requests', ''),
            status=Reservation.ReservationStatus.PENDING
        )

    serializer = serializers.ReservationSerializer(reservation)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


def check_table_availability(table, date, time, duration_hours=2):
    """Check if table is available for the given date and time"""

    # Check working hours
    try:
        working_hours = WorkingHours.objects.get(
            cafe=table.cafe,
            day_of_week=date.weekday()
        )
        if working_hours.is_closed:
            return False

        reservation_datetime = datetime.combine(date, time)
        opening_datetime = datetime.combine(date, working_hours.opening_time)
        closing_datetime = datetime.combine(date, working_hours.closing_time)

        if not (opening_datetime <= reservation_datetime <= closing_datetime):
            return False

    except WorkingHours.DoesNotExist:
        return False

    # Check holidays
    if Holiday.objects.filter(
        cafe=table.cafe,
        date=date,
        is_closed=True
    ).exists():
        return False

    # Check existing reservations
    end_time = (datetime.combine(date, time) + timedelta(hours=duration_hours)).time()

    conflicts = Reservation.objects.filter(
        table=table,
        reservation_date=date,
        status__in=[Reservation.ReservationStatus.PENDING, Reservation.ReservationStatus.CONFIRMED]
    ).filter(
        # Check for time overlap
        models.Q(reservation_time__lt=end_time) &
        models.Q(reservation_time__gte=time)
    )

    return not conflicts.exists()