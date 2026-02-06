from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import render
from .models import Cafe, Table, WorkingHours, Holiday
from . import serializers


class CafeViewSet(viewsets.ModelViewSet):
    """Cafe management viewset"""

    queryset = Cafe.objects.all()
    serializer_class = serializers.CafeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return super().get_permissions()


class TableViewSet(viewsets.ModelViewSet):
    """Table management viewset"""

    queryset = Table.objects.all()
    serializer_class = serializers.TableSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'capacity', 'status', 'is_active']


class WorkingHoursViewSet(viewsets.ModelViewSet):
    """Working hours management viewset"""

    queryset = WorkingHours.objects.all()
    serializer_class = serializers.WorkingHoursSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'day_of_week']


class HolidayViewSet(viewsets.ModelViewSet):
    """Holiday management viewset"""

    queryset = Holiday.objects.all()
    serializer_class = serializers.HolidaySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'date']


def admin_dashboard(request):
    """Admin dashboard view"""

    # Check if user is authenticated and is cafe admin
    if not request.user.is_authenticated or not request.user.is_cafe_admin:
        from django.shortcuts import redirect
        return redirect('/login/')

    context = {
        'cafe_id': request.user.cafe.id if request.user.cafe else None,
        'user': request.user,
    }

    return render(request, 'admin/dashboard.html', context)