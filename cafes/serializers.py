from rest_framework import serializers
from .models import Cafe, Table, WorkingHours, Holiday


class CafeSerializer(serializers.ModelSerializer):
    """Serializer for Cafe model"""

    class Meta:
        model = Cafe
        fields = '__all__'


class TableSerializer(serializers.ModelSerializer):
    """Serializer for Table model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)

    class Meta:
        model = Table
        fields = '__all__'


class WorkingHoursSerializer(serializers.ModelSerializer):
    """Serializer for WorkingHours model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = WorkingHours
        fields = '__all__'


class HolidaySerializer(serializers.ModelSerializer):
    """Serializer for Holiday model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)

    class Meta:
        model = Holiday
        fields = '__all__'