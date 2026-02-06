from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class Cafe(models.Model):
    """Cafe model representing a cafe business"""

    name = models.CharField(max_length=200, verbose_name=_('Cafe Name'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    address = models.TextField(verbose_name=_('Address'))
    phone_number = models.CharField(max_length=20, blank=True, verbose_name=_('Phone Number'))
    email = models.EmailField(blank=True, verbose_name=_('Email'))

    # Location
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name=_('Latitude')
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name=_('Longitude')
    )

    # Business info
    license_number = models.CharField(max_length=100, blank=True, verbose_name=_('License Number'))
    tax_id = models.CharField(max_length=50, blank=True, verbose_name=_('Tax ID'))

    # Settings
    max_reservation_advance_days = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(1), MaxValueValidator(365)],
        verbose_name=_('Max Reservation Advance Days')
    )
    min_reservation_notice_hours = models.PositiveIntegerField(
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(24)],
        verbose_name=_('Min Reservation Notice Hours')
    )

    # Status
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Cafe')
        verbose_name_plural = _('Cafes')
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Table(models.Model):
    """Table model representing cafe tables"""

    class TableStatus(models.TextChoices):
        AVAILABLE = 'AVAILABLE', _('Available')
        RESERVED = 'RESERVED', _('Reserved')
        OCCUPIED = 'OCCUPIED', _('Occupied')
        MAINTENANCE = 'MAINTENANCE', _('Under Maintenance')

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='tables',
        verbose_name=_('Cafe')
    )

    table_number = models.CharField(max_length=10, verbose_name=_('Table Number'))
    capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name=_('Capacity')
    )

    # Location within cafe
    section = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('Section')
    )

    # Features
    is_window_seat = models.BooleanField(default=False, verbose_name=_('Window Seat'))
    is_outdoor = models.BooleanField(default=False, verbose_name=_('Outdoor'))
    has_power_outlet = models.BooleanField(default=False, verbose_name=_('Power Outlet'))

    # Status
    status = models.CharField(
        max_length=20,
        choices=TableStatus.choices,
        default=TableStatus.AVAILABLE,
        verbose_name=_('Status')
    )

    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Table')
        verbose_name_plural = _('Tables')
        ordering = ['table_number']
        unique_together = ['cafe', 'table_number']

    def __str__(self):
        return f"{self.cafe.name} - Table {self.table_number} ({self.capacity} seats)"


class WorkingHours(models.Model):
    """Working hours for cafe"""

    DAYS_OF_WEEK = [
        (0, _('Monday')),
        (1, _('Tuesday')),
        (2, _('Wednesday')),
        (3, _('Thursday')),
        (4, _('Friday')),
        (5, _('Saturday')),
        (6, _('Sunday')),
    ]

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='working_hours',
        verbose_name=_('Cafe')
    )

    day_of_week = models.IntegerField(
        choices=DAYS_OF_WEEK,
        verbose_name=_('Day of Week')
    )

    opening_time = models.TimeField(verbose_name=_('Opening Time'))
    closing_time = models.TimeField(verbose_name=_('Closing Time'))

    is_closed = models.BooleanField(default=False, verbose_name=_('Is Closed'))

    class Meta:
        verbose_name = _('Working Hour')
        verbose_name_plural = _('Working Hours')
        ordering = ['day_of_week']
        unique_together = ['cafe', 'day_of_week']

    def __str__(self):
        day_name = dict(self.DAYS_OF_WEEK)[self.day_of_week]
        if self.is_closed:
            return f"{self.cafe.name} - {day_name}: Closed"
        return f"{self.cafe.name} - {day_name}: {self.opening_time} - {self.closing_time}"


class Holiday(models.Model):
    """Holiday/special days when cafe is closed or has different hours"""

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='holidays',
        verbose_name=_('Cafe')
    )

    date = models.DateField(verbose_name=_('Date'))
    name = models.CharField(max_length=200, verbose_name=_('Holiday Name'))

    # Special hours (optional)
    opening_time = models.TimeField(null=True, blank=True, verbose_name=_('Opening Time'))
    closing_time = models.TimeField(null=True, blank=True, verbose_name=_('Closing Time'))

    is_closed = models.BooleanField(default=True, verbose_name=_('Is Closed'))
    description = models.TextField(blank=True, verbose_name=_('Description'))

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Holiday')
        verbose_name_plural = _('Holidays')
        ordering = ['date']
        unique_together = ['cafe', 'date']

    def __str__(self):
        return f"{self.cafe.name} - {self.date}: {self.name}"
