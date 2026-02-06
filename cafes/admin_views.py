from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Sum, Avg, Q
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta, datetime
from .models import Cafe, Table, WorkingHours, Holiday
from . import serializers


class CafeAdminViewSet(viewsets.ModelViewSet):
    """Admin viewset for cafe management"""

    queryset = Cafe.objects.all()
    serializer_class = serializers.CafeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Cafe admins can only manage their cafe
        if user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(id=user.cafe.id)

        return queryset

    @action(detail=True, methods=['get'])
    def dashboard_stats(self, request, pk=None):
        """Get dashboard statistics for a cafe"""
        cafe = self.get_object()

        # Date range (last 30 days)
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=30)

        # Reservation stats
        reservations = cafe.reservations.filter(
            reservation_date__range=[start_date, end_date]
        )

        total_reservations = reservations.count()
        confirmed_reservations = reservations.filter(status='CONFIRMED').count()
        cancelled_reservations = reservations.filter(status='CANCELLED').count()
        completed_reservations = reservations.filter(status='COMPLETED').count()

        # Revenue stats
        payments = cafe.reservations.filter(
            reservation_date__range=[start_date, end_date]
        ).aggregate(
            total_revenue=Sum('payments__amount'),
            total_deposits=Sum('payments__amount', filter=Q(payments__payment_type='DEPOSIT'))
        )

        # Table utilization
        total_tables = cafe.tables.filter(is_active=True).count()
        reserved_tables_today = cafe.reservations.filter(
            reservation_date=timezone.now().date(),
            status__in=['PENDING', 'CONFIRMED']
        ).values('table').distinct().count()

        # Popular time slots
        popular_times = reservations.filter(
            status__in=['CONFIRMED', 'COMPLETED']
        ).values('reservation_time').annotate(
            count=Count('id')
        ).order_by('-count')[:5]

        return Response({
            'reservations': {
                'total': total_reservations,
                'confirmed': confirmed_reservations,
                'cancelled': cancelled_reservations,
                'completed': completed_reservations,
                'confirmation_rate': (confirmed_reservations / total_reservations * 100) if total_reservations > 0 else 0
            },
            'revenue': {
                'total': payments['total_revenue'] or 0,
                'deposits': payments['total_deposits'] or 0
            },
            'tables': {
                'total': total_tables,
                'utilization_today': (reserved_tables_today / total_tables * 100) if total_tables > 0 else 0
            },
            'popular_times': list(popular_times)
        })

    @action(detail=True, methods=['get'])
    def reservations_chart(self, request, pk=None):
        """Get reservations data for charts"""
        cafe = self.get_object()

        # Last 30 days
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=30)

        # Daily reservations
        daily_data = cafe.reservations.filter(
            reservation_date__range=[start_date, end_date]
        ).annotate(
            date=TruncDate('reservation_date')
        ).values('date').annotate(
            total=Count('id'),
            confirmed=Count('id', filter=Q(status='CONFIRMED')),
            cancelled=Count('id', filter=Q(status='CANCELLED'))
        ).order_by('date')

        return Response({
            'daily_reservations': list(daily_data),
            'period': {
                'start': start_date,
                'end': end_date
            }
        })

    @action(detail=True, methods=['get'])
    def table_availability(self, request, pk=None):
        """Get table availability for a specific date"""
        cafe = self.get_object()
        date = request.query_params.get('date')

        if not date:
            date = timezone.now().date()
        else:
            try:
                date = datetime.strptime(date, '%Y-%m-%d').date()
            except ValueError:
                return Response(
                    {'error': 'Invalid date format. Use YYYY-MM-DD'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Get all active tables
        tables = cafe.tables.filter(is_active=True)
        table_data = []

        for table in tables:
            # Check reservations for this table on the given date
            reservations = cafe.reservations.filter(
                table=table,
                reservation_date=date,
                status__in=['PENDING', 'CONFIRMED']
            ).order_by('reservation_time')

            table_data.append({
                'table': serializers.TableSerializer(table).data,
                'reservations': serializers.ReservationSerializer(reservations, many=True).data,
                'is_available_today': reservations.count() == 0
            })

        return Response({
            'date': date,
            'tables': table_data
        })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def cafe_analytics(request, cafe_id):
    """Comprehensive cafe analytics"""

    try:
        cafe = Cafe.objects.get(id=cafe_id)
    except Cafe.DoesNotExist:
        return Response(
            {'error': 'Cafe not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Check permissions
    user = request.user
    if not (user.is_super_admin or (user.is_cafe_admin and user.cafe == cafe)):
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )

    # Time period
    period = request.query_params.get('period', '30d')
    if period == '7d':
        days = 7
    elif period == '90d':
        days = 90
    else:
        days = 30

    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)

    # Revenue analytics
    revenue_data = cafe.reservations.filter(
        reservation_date__range=[start_date, end_date]
    ).aggregate(
        total_revenue=Sum('payments__amount'),
        avg_reservation_value=Avg('payments__amount'),
        total_reservations=Count('id'),
        confirmed_reservations=Count('id', filter=Q(status='CONFIRMED')),
        completed_reservations=Count('id', filter=Q(status='COMPLETED'))
    )

    # Customer analytics
    customer_data = cafe.reservations.filter(
        reservation_date__range=[start_date, end_date]
    ).aggregate(
        unique_customers=Count('customer', distinct=True),
        returning_customers=Count('customer', distinct=True, filter=Q(customer__reservations__reservation_date__lt=start_date))
    )

    # Menu performance
    menu_performance = cafe.reservations.filter(
        reservation_date__range=[start_date, end_date],
        status__in=['CONFIRMED', 'COMPLETED']
    ).values('table__capacity').annotate(
        count=Count('id')
    ).order_by('-count')

    return Response({
        'period': {
            'start': start_date,
            'end': end_date,
            'days': days
        },
        'revenue': revenue_data,
        'customers': customer_data,
        'menu_performance': list(menu_performance),
        'generated_at': timezone.now()
    })