from rest_framework import serializers
from .models import Reservation, Waitlist, ReservationNote


class ReservationNoteSerializer(serializers.ModelSerializer):
    """Serializer for ReservationNote model"""

    author_name = serializers.CharField(source='author.get_full_name', read_only=True)

    class Meta:
        model = ReservationNote
        fields = '__all__'


class ReservationSerializer(serializers.ModelSerializer):
    """Serializer for Reservation model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    customer_name = serializers.CharField(source='customer.get_full_name', read_only=True)
    table_info = serializers.CharField(source='table.__str__', read_only=True)
    notes = ReservationNoteSerializer(many=True, read_only=True)

    class Meta:
        model = Reservation
        fields = '__all__'


class WaitlistSerializer(serializers.ModelSerializer):
    """Serializer for Waitlist model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    customer_name = serializers.CharField(source='customer.get_full_name', read_only=True)

    class Meta:
        model = Waitlist
        fields = '__all__'