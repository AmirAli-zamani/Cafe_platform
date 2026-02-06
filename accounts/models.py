from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator


class User(AbstractUser):
    """Custom user model with role-based authentication"""

    class Role(models.TextChoices):
        CUSTOMER = 'CUSTOMER', _('Customer')
        CAFE_ADMIN = 'CAFE_ADMIN', _('Cafe Admin')
        SUPER_ADMIN = 'SUPER_ADMIN', _('Super Admin')

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
        verbose_name=_('Role')
    )

    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message=_("Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed.")
    )
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        null=True,
        verbose_name=_('Phone Number')
    )

    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name=_('Avatar')
    )

    # Cafe admin specific fields
    cafe = models.ForeignKey(
        'cafes.Cafe',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admins',
        verbose_name=_('Managed Cafe')
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name()} ({self.username}) - {self.get_role_display()}"

    @property
    def is_customer(self):
        return self.role == self.Role.CUSTOMER

    @property
    def is_cafe_admin(self):
        return self.role == self.Role.CAFE_ADMIN

    @property
    def is_super_admin(self):
        return self.role == self.Role.SUPER_ADMIN
