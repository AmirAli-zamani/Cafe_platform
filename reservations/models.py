from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from cafes.models import Cafe, Table
from accounts.models import User


class Reservation(models.Model):
    """Reservation model"""

    class ReservationStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        CONFIRMED = 'CONFIRMED', _('Confirmed')
        CANCELLED = 'CANCELLED', _('Cancelled')
        COMPLETED = 'COMPLETED', _('Completed')
        NO_SHOW = 'NO_SHOW', _('No Show')

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name=_('Cafe')
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name=_('Customer')
    )

    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name=_('Table')
    )

    # Reservation details
    reservation_date = models.DateField(verbose_name=_('Reservation Date'))
    reservation_time = models.TimeField(verbose_name=_('Reservation Time'))
    duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=2.0,
        validators=[MinValueValidator(0.5), MaxValueValidator(12)],
        verbose_name=_('Duration (hours)')
    )

    number_of_guests = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_('Number of Guests')
    )

    # Contact info
    customer_name = models.CharField(max_length=200, verbose_name=_('Customer Name'))
    customer_phone = models.CharField(max_length=20, verbose_name=_('Customer Phone'))
    customer_email = models.EmailField(verbose_name=_('Customer Email'))

    # Special requests
    special_requests = models.TextField(blank=True, verbose_name=_('Special Requests'))

    # Status and tracking
    status = models.CharField(
        max_length=20,
        choices=ReservationStatus.choices,
        default=ReservationStatus.PENDING,
        verbose_name=_('Status')
    )

    # Payment
    deposit_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name=_('Deposit Amount')
    )

    deposit_paid = models.BooleanField(default=False, verbose_name=_('Deposit Paid'))

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Confirmed At'))
    cancelled_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Cancelled At'))

    class Meta:
        verbose_name = _('Reservation')
        verbose_name_plural = _('Reservations')
        ordering = ['-reservation_date', '-reservation_time']
        unique_together = ['table', 'reservation_date', 'reservation_time']

    def __str__(self):
        return f"{self.customer_name} - {self.table} - {self.reservation_date} {self.reservation_time}"

    @property
    def reservation_datetime(self):
        """Combined date and time"""
        from datetime import datetime
        return datetime.combine(self.reservation_date, self.reservation_time)

    @property
    def is_past(self):
        """Check if reservation is in the past"""
        return self.reservation_datetime < timezone.now()

    @property
    def can_cancel(self):
        """Check if reservation can be cancelled"""
        if self.status in [self.ReservationStatus.CANCELLED, self.ReservationStatus.COMPLETED]:
            return False
        # Allow cancellation up to 2 hours before reservation
        return (self.reservation_datetime - timezone.now()).total_seconds() > 7200

    def save(self, *args, **kwargs):
        # Auto-update timestamps based on status
        if self.status == self.ReservationStatus.CONFIRMED and not self.confirmed_at:
            self.confirmed_at = timezone.now()
        elif self.status == self.ReservationStatus.CANCELLED and not self.cancelled_at:
            self.cancelled_at = timezone.now()
        super().save(*args, **kwargs)


class ReservationNote(models.Model):
    """Notes/comments on reservations"""

    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name=_('Reservation')
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('Author')
    )

    note = models.TextField(verbose_name=_('Note'))
    is_internal = models.BooleanField(default=True, verbose_name=_('Internal Note'))

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Reservation Note')
        verbose_name_plural = _('Reservation Notes')
        ordering = ['-created_at']

    def __str__(self):
        return f"Note on {self.reservation} by {self.author}"


class Waitlist(models.Model):
    """Waitlist for reservations when tables are not available"""

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='waitlist',
        verbose_name=_('Cafe')
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='waitlist_entries',
        verbose_name=_('Customer')
    )

    # Waitlist details
    preferred_date = models.DateField(verbose_name=_('Preferred Date'))
    preferred_time = models.TimeField(verbose_name=_('Preferred Time'))
    flexibility_hours = models.PositiveIntegerField(
        default=2,
        verbose_name=_('Flexibility (hours)')
    )

    number_of_guests = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_('Number of Guests')
    )

    # Contact info
    customer_name = models.CharField(max_length=200, verbose_name=_('Customer Name'))
    customer_phone = models.CharField(max_length=20, verbose_name=_('Customer Phone'))
    customer_email = models.EmailField(verbose_name=_('Customer Email'))

    special_requests = models.TextField(blank=True, verbose_name=_('Special Requests'))

    # Status
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    notified_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Notified At'))

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Waitlist Entry')
        verbose_name_plural = _('Waitlist Entries')
        ordering = ['preferred_date', 'preferred_time']

    def __str__(self):
        return f"{self.customer_name} - {self.preferred_date} {self.preferred_time}"
