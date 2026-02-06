from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from colorfield.serializers import ColorField
from .models import BrandingTheme, BrandingAsset


class BrandingThemeSerializer(serializers.ModelSerializer):
    """Serializer for BrandingTheme model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    css_variables = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = BrandingTheme
        fields = '__all__'

    def get_css_variables(self, obj):
        return obj.get_css_variables()

    def validate_primary_color(self, value):
        """Validate color format"""
        if not value.startswith('#') or len(value) != 7:
            raise serializers.ValidationError(_("Color must be in hex format (#RRGGBB)"))
        return value

    def validate_background_overlay_opacity(self, value):
        """Validate opacity range"""
        if not (0 <= value <= 1):
            raise serializers.ValidationError(_("Opacity must be between 0 and 1"))
        return value

    def validate(self, attrs):
        """Validate theme data"""
        # Ensure cafe uniqueness for active themes
        cafe = attrs.get('cafe')
        is_active = attrs.get('is_active', False)

        if cafe and is_active:
            existing_active = BrandingTheme.objects.filter(
                cafe=cafe,
                is_active=True
            ).exclude(pk=self.instance.pk if self.instance else None)

            if existing_active.exists():
                raise serializers.ValidationError({
                    'is_active': _("Only one theme can be active per cafe")
                })

        return attrs


class BrandingThemeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating branding themes"""

    class Meta:
        model = BrandingTheme
        fields = ['name', 'cafe']

    def create(self, validated_data):
        """Create theme with default values"""
        defaults = {
            'primary_color': '#007bff',
            'secondary_color': '#6c757d',
            'accent_color': '#28a745',
            'success_color': '#28a745',
            'warning_color': '#ffc107',
            'danger_color': '#dc3545',
            'text_primary': '#212529',
            'text_secondary': '#6c757d',
            'text_light': '#f8f9fa',
            'background_primary': '#ffffff',
            'background_secondary': '#f8f9fa',
            'background_dark': '#343a40',
            'font_family_primary': 'Inter, sans-serif',
            'font_family_heading': 'Inter, sans-serif',
            'border_radius_small': '0.25rem',
            'border_radius_medium': '0.375rem',
            'border_radius_large': '0.5rem',
            'shadow_small': '0 1px 3px rgba(0,0,0,0.12)',
            'shadow_medium': '0 4px 6px rgba(0,0,0,0.07)',
            'shadow_large': '0 10px 25px rgba(0,0,0,0.19)',
            'animation_duration_fast': '0.15s',
            'animation_duration_normal': '0.3s',
            'animation_duration_slow': '0.5s',
            'background_overlay_opacity': 0.5,
            'background_overlay_color': '#000000',
        }

        for field, value in defaults.items():
            if field not in validated_data:
                validated_data[field] = value

        return super().create(validated_data)


class BrandingAssetSerializer(serializers.ModelSerializer):
    """Serializer for BrandingAsset model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    file_url = serializers.SerializerMethodField(read_only=True)
    file_size = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = BrandingAsset
        fields = '__all__'

    def get_file_url(self, obj):
        if obj.file:
            return obj.file.url
        return None

    def get_file_size(self, obj):
        if obj.file:
            try:
                return obj.file.size
            except:
                return None
        return None

    def validate_file(self, value):
        """Validate file type and size"""
        if value:
            # Check file size (max 5MB)
            if value.size > 5 * 1024 * 1024:
                raise serializers.ValidationError(_("File size must be less than 5MB"))

            # Check file type
            allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'video/mp4']
            if hasattr(value, 'content_type') and value.content_type not in allowed_types:
                raise serializers.ValidationError(_("File type not supported"))

        return value


class BrandingAssetCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating branding assets"""

    class Meta:
        model = BrandingAsset
        fields = ['asset_type', 'name', 'file', 'alt_text', 'cafe']

    def validate(self, attrs):
        """Validate asset data"""
        asset_type = attrs.get('asset_type')
        cafe = attrs.get('cafe')

        # For logos and favicons, ensure uniqueness per cafe
        if asset_type in ['LOGO', 'FAVICON']:
            existing = BrandingAsset.objects.filter(
                cafe=cafe,
                asset_type=asset_type,
                is_active=True
            )
            if existing.exists():
                # Optionally deactivate old ones
                existing.update(is_active=False)

        return attrs


class ThemePreviewSerializer(serializers.Serializer):
    """Serializer for theme preview data"""

    primary_color = ColorField(default='#007bff')
    secondary_color = ColorField(default='#6c757d')
    accent_color = ColorField(default='#28a745')
    background_primary = ColorField(default='#ffffff')
    background_secondary = ColorField(default='#f8f9fa')
    font_family_primary = serializers.CharField(default='Inter, sans-serif')

    def get_css_variables(self):
        """Generate CSS variables from preview data"""
        return {
            '--primary-color': self.validated_data.get('primary_color', '#007bff'),
            '--secondary-color': self.validated_data.get('secondary_color', '#6c757d'),
            '--accent-color': self.validated_data.get('accent_color', '#28a745'),
            '--bg-primary': self.validated_data.get('background_primary', '#ffffff'),
            '--bg-secondary': self.validated_data.get('background_secondary', '#f8f9fa'),
            '--font-primary': self.validated_data.get('font_family_primary', 'Inter, sans-serif'),
        }