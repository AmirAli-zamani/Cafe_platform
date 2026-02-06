from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from .models import BrandingTheme, BrandingAsset
from . import serializers


class BrandingThemeViewSet(viewsets.ModelViewSet):
    """Branding theme management viewset"""

    queryset = BrandingTheme.objects.all()
    serializer_class = serializers.BrandingThemeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'is_active']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Cafe admins can only manage their cafe's themes
        if user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(cafe=user.cafe)

        return queryset

    def perform_create(self, serializer):
        """Ensure cafe admins can only create themes for their cafe"""
        user = self.request.user
        if user.is_cafe_admin and user.cafe:
            serializer.save(cafe=user.cafe)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a theme for the cafe"""
        theme = self.get_object()
        user = request.user

        # Deactivate all other themes for this cafe
        BrandingTheme.objects.filter(cafe=theme.cafe).update(is_active=False)

        # Activate this theme
        theme.is_active = True
        theme.save()

        serializer = self.get_serializer(theme)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """Duplicate a theme"""
        theme = self.get_object()

        # Create duplicate
        theme.pk = None
        theme.name = f"{theme.name} (Copy)"
        theme.is_active = False
        theme.save()

        serializer = self.get_serializer(theme)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def css_variables(self, request, pk=None):
        """Get CSS custom properties for the theme"""
        theme = self.get_object()
        css_vars = theme.get_css_variables()

        return Response({
            'theme_id': theme.id,
            'theme_name': theme.name,
            'css_variables': css_vars
        })

    @action(detail=True, methods=['post'])
    def reset_to_defaults(self, request, pk=None):
        """Reset theme to default values"""
        theme = self.get_object()

        # Reset to default values
        default_values = {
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

        for field, value in default_values.items():
            setattr(theme, field, value)

        theme.save()

        serializer = self.get_serializer(theme)
        return Response(serializer.data)


class BrandingAssetViewSet(viewsets.ModelViewSet):
    """Branding asset management viewset"""

    queryset = BrandingAsset.objects.all()
    serializer_class = serializers.BrandingAssetSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'asset_type', 'is_active']

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Cafe admins can only manage their cafe's assets
        if user.is_cafe_admin and user.cafe:
            queryset = queryset.filter(cafe=user.cafe)

        return queryset

    def perform_create(self, serializer):
        """Ensure cafe admins can only create assets for their cafe"""
        user = self.request.user
        if user.is_cafe_admin and user.cafe:
            serializer.save(cafe=user.cafe)
        else:
            serializer.save()

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get assets grouped by type"""
        cafe_id = request.query_params.get('cafe_id')
        if not cafe_id:
            return Response(
                {'error': 'cafe_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        assets_by_type = {}
        for asset_type, _ in BrandingAsset.AssetType.choices:
            assets = BrandingAsset.objects.filter(
                cafe_id=cafe_id,
                asset_type=asset_type,
                is_active=True
            )
            serializer = self.get_serializer(assets, many=True)
            assets_by_type[asset_type] = serializer.data

        return Response(assets_by_type)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_active_theme(request, cafe_id):
    """Get active theme for a cafe"""
    try:
        theme = BrandingTheme.objects.get(cafe_id=cafe_id, is_active=True)
        serializer = serializers.BrandingThemeSerializer(theme)
        return Response(serializer.data)
    except BrandingTheme.DoesNotExist:
        return Response(
            {'error': 'No active theme found for this cafe'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_theme_css(request, cafe_id):
    """Get CSS variables for cafe's active theme"""
    try:
        theme = BrandingTheme.objects.get(cafe_id=cafe_id, is_active=True)
        css_vars = theme.get_css_variables()

        # Generate CSS content
        css_content = ":root {\n"
        for var_name, var_value in css_vars.items():
            css_content += f"  {var_name}: {var_value};\n"
        css_content += "}\n"

        return Response({
            'css_variables': css_vars,
            'css_content': css_content,
            'theme_name': theme.name
        })
    except BrandingTheme.DoesNotExist:
        return Response(
            {'error': 'No active theme found for this cafe'},
            status=status.HTTP_404_NOT_FOUND
        )