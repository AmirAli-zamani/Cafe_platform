from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from reservations.models import Reservation
from accounts.models import User


class Payment(models.Model):
    """Payment model for handling transactions"""

    class PaymentStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        PROCESSING = 'PROCESSING', _('Processing')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')
        CANCELLED = 'CANCELLED', _('Cancelled')
        REFUNDED = 'REFUNDED', _('Refunded')

    class PaymentType(models.TextChoices):
        DEPOSIT = 'DEPOSIT', _('Reservation Deposit')
        FULL_PAYMENT = 'FULL_PAYMENT', _('Full Payment')
        REFUND = 'REFUND', _('Refund')

    # Related objects
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name=_('Reservation')
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name=_('Customer')
    )

    # Payment details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name=_('Amount')
    )

    currency = models.CharField(
        max_length=3,
        default='USD',
        verbose_name=_('Currency')
    )

    payment_type = models.CharField(
        max_length=20,
        choices=PaymentType.choices,
        default=PaymentType.DEPOSIT,
        verbose_name=_('Payment Type')
    )

    # Gateway integration
    gateway = models.CharField(
        max_length=50,
        default='stripe',  # Can be extended for other gateways
        verbose_name=_('Payment Gateway')
    )

    gateway_transaction_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_('Gateway Transaction ID')
    )

    # Status
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        verbose_name=_('Status')
    )

    # Additional data
    gateway_response = models.JSONField(
        null=True,
        blank=True,
        verbose_name=_('Gateway Response')
    )

    failure_reason = models.TextField(blank=True, verbose_name=_('Failure Reason'))

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Completed At'))

    class Meta:
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.payment_type} - {self.amount} {self.currency} - {self.status}"

    @property
    def is_successful(self):
        return self.status == self.PaymentStatus.COMPLETED

    @property
    def can_refund(self):
        return self.status == self.PaymentStatus.COMPLETED and self.payment_type != self.PaymentType.REFUND


class Refund(models.Model):
    """Refund model for handling refunds"""

    class RefundStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        PROCESSING = 'PROCESSING', _('Processing')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')
        CANCELLED = 'CANCELLED', _('Cancelled')

    original_payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='refunds',
        verbose_name=_('Original Payment')
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name=_('Refund Amount')
    )

    reason = models.TextField(verbose_name=_('Refund Reason'))

    # Gateway integration
    gateway_refund_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_('Gateway Refund ID')
    )

    status = models.CharField(
        max_length=20,
        choices=RefundStatus.choices,
        default=RefundStatus.PENDING,
        verbose_name=_('Status')
    )

    gateway_response = models.JSONField(
        null=True,
        blank=True,
        verbose_name=_('Gateway Response')
    )

    failure_reason = models.TextField(blank=True, verbose_name=_('Failure Reason'))

    # Processed by
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_refunds',
        verbose_name=_('Processed By')
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Completed At'))

    class Meta:
        verbose_name = _('Refund')
        verbose_name_plural = _('Refunds')
        ordering = ['-created_at']

    def __str__(self):
        return f"Refund {self.amount} - {self.status}"

    @property
    def is_successful(self):
        return self.status == self.RefundStatus.COMPLETED


class PaymentGateway(models.Model):
    """Payment gateway configuration"""

    name = models.CharField(max_length=100, verbose_name=_('Gateway Name'))
    gateway_type = models.CharField(max_length=50, verbose_name=_('Gateway Type'))

    # Configuration
    api_key = models.CharField(max_length=255, blank=True, verbose_name=_('API Key'))
    api_secret = models.CharField(max_length=255, blank=True, verbose_name=_('API Secret'))
    webhook_secret = models.CharField(max_length=255, blank=True, verbose_name=_('Webhook Secret'))

    # Settings
    is_active = models.BooleanField(default=False, verbose_name=_('Is Active'))
    test_mode = models.BooleanField(default=True, verbose_name=_('Test Mode'))

    # Supported currencies
    supported_currencies = models.JSONField(default=list, verbose_name=_('Supported Currencies'))

    # Rate limiting
    max_daily_transactions = models.PositiveIntegerField(
        default=1000,
        verbose_name=_('Max Daily Transactions')
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Payment Gateway')
        verbose_name_plural = _('Payment Gateways')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({'Test' if self.test_mode else 'Live'})"
