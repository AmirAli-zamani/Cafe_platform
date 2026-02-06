from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from colorfield.fields import ColorField
from cafes.models import Cafe


class BrandingTheme(models.Model):
    """Branding theme for cafe customization"""

    cafe = models.OneToOneField(
        Cafe,
        on_delete=models.CASCADE,
        related_name='branding',
        verbose_name=_('Cafe')
    )

    # Theme name
    name = models.CharField(
        max_length=100,
        default='Default Theme',
        verbose_name=_('Theme Name')
    )

    # Color palette
    primary_color = ColorField(default='#007bff', verbose_name=_('Primary Color'))
    secondary_color = ColorField(default='#6c757d', verbose_name=_('Secondary Color'))
    accent_color = ColorField(default='#28a745', verbose_name=_('Accent Color'))
    success_color = ColorField(default='#28a745', verbose_name=_('Success Color'))
    warning_color = ColorField(default='#ffc107', verbose_name=_('Warning Color'))
    danger_color = ColorField(default='#dc3545', verbose_name=_('Danger Color'))

    # Text colors
    text_primary = ColorField(default='#212529', verbose_name=_('Primary Text Color'))
    text_secondary = ColorField(default='#6c757d', verbose_name=_('Secondary Text Color'))
    text_light = ColorField(default='#f8f9fa', verbose_name=_('Light Text Color'))

    # Background colors
    background_primary = ColorField(default='#ffffff', verbose_name=_('Primary Background'))
    background_secondary = ColorField(default='#f8f9fa', verbose_name=_('Secondary Background'))
    background_dark = ColorField(default='#343a40', verbose_name=_('Dark Background'))

    # Background images/media
    background_image = models.ImageField(
        upload_to='branding/backgrounds/',
        blank=True,
        null=True,
        verbose_name=_('Background Image')
    )

    background_video = models.FileField(
        upload_to='branding/videos/',
        blank=True,
        null=True,
        verbose_name=_('Background Video')
    )

    # Background settings
    background_overlay_opacity = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.5,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
        verbose_name=_('Background Overlay Opacity')
    )

    background_overlay_color = ColorField(default='#000000', verbose_name=_('Background Overlay Color'))

    # Typography
    font_family_primary = models.CharField(
        max_length=100,
        default='Inter, sans-serif',
        verbose_name=_('Primary Font Family')
    )

    font_family_heading = models.CharField(
        max_length=100,
        default='Inter, sans-serif',
        verbose_name=_('Heading Font Family')
    )

    # Border radius
    border_radius_small = models.CharField(
        max_length=10,
        default='0.25rem',
        verbose_name=_('Small Border Radius')
    )

    border_radius_medium = models.CharField(
        max_length=10,
        default='0.375rem',
        verbose_name=_('Medium Border Radius')
    )

    border_radius_large = models.CharField(
        max_length=10,
        default='0.5rem',
        verbose_name=_('Large Border Radius')
    )

    # Shadows
    shadow_small = models.CharField(
        max_length=50,
        default='0 1px 3px rgba(0,0,0,0.12)',
        verbose_name=_('Small Shadow')
    )

    shadow_medium = models.CharField(
        max_length=50,
        default='0 4px 6px rgba(0,0,0,0.07)',
        verbose_name=_('Medium Shadow')
    )

    shadow_large = models.CharField(
        max_length=50,
        default='0 10px 25px rgba(0,0,0,0.19)',
        verbose_name=_('Large Shadow')
    )

    # Animations
    animation_duration_fast = models.CharField(
        max_length=10,
        default='0.15s',
        verbose_name=_('Fast Animation Duration')
    )

    animation_duration_normal = models.CharField(
        max_length=10,
        default='0.3s',
        verbose_name=_('Normal Animation Duration')
    )

    animation_duration_slow = models.CharField(
        max_length=10,
        default='0.5s',
        verbose_name=_('Slow Animation Duration')
    )

    # Status
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Branding Theme')
        verbose_name_plural = _('Branding Themes')

    def __str__(self):
        return f"{self.cafe.name} - {self.name}"

    def get_css_variables(self):
        """Generate CSS custom properties for theming"""
        return {
            '--primary-color': self.primary_color,
            '--secondary-color': self.secondary_color,
            '--accent-color': self.accent_color,
            '--success-color': self.success_color,
            '--warning-color': self.warning_color,
            '--danger-color': self.danger_color,
            '--text-primary': self.text_primary,
            '--text-secondary': self.text_secondary,
            '--text-light': self.text_light,
            '--bg-primary': self.background_primary,
            '--bg-secondary': self.background_secondary,
            '--bg-dark': self.background_dark,
            '--font-primary': self.font_family_primary,
            '--font-heading': self.font_family_heading,
            '--border-radius-sm': self.border_radius_small,
            '--border-radius-md': self.border_radius_medium,
            '--border-radius-lg': self.border_radius_large,
            '--shadow-sm': self.shadow_small,
            '--shadow-md': self.shadow_medium,
            '--shadow-lg': self.shadow_large,
            '--animation-fast': self.animation_duration_fast,
            '--animation-normal': self.animation_duration_normal,
            '--animation-slow': self.animation_duration_slow,
            '--bg-overlay-opacity': str(self.background_overlay_opacity),
            '--bg-overlay-color': self.background_overlay_color,
        }


class BrandingAsset(models.Model):
    """Additional branding assets like logos, icons"""

    class AssetType(models.TextChoices):
        LOGO = 'LOGO', _('Logo')
        ICON = 'ICON', _('Icon')
        FAVICON = 'FAVICON', _('Favicon')
        SOCIAL_MEDIA = 'SOCIAL_MEDIA', _('Social Media Image')

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='branding_assets',
        verbose_name=_('Cafe')
    )

    asset_type = models.CharField(
        max_length=20,
        choices=AssetType.choices,
        verbose_name=_('Asset Type')
    )

    name = models.CharField(max_length=100, verbose_name=_('Asset Name'))
    file = models.FileField(
        upload_to='branding/assets/',
        verbose_name=_('File')
    )

    alt_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Alt Text')
    )

    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Branding Asset')
        verbose_name_plural = _('Branding Assets')
        ordering = ['asset_type', 'name']

    def __str__(self):
        return f"{self.cafe.name} - {self.get_asset_type_display()} - {self.name}"
