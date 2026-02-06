from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Category, MenuItem, MenuItemImage
from . import serializers


class CategoryViewSet(viewsets.ModelViewSet):
    """Category management viewset"""

    queryset = Category.objects.all()
    serializer_class = serializers.CategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cafe', 'is_active']
    search_fields = ['name', 'description']

    def get_queryset(self):
        queryset = super().get_queryset()
        cafe_id = self.request.query_params.get('cafe_id')
        if cafe_id:
            queryset = queryset.filter(cafe_id=cafe_id)
        return queryset

    def perform_create(self, serializer):
        # Ensure only cafe admins can create categories for their cafe
        if self.request.user.is_cafe_admin and self.request.user.cafe:
            serializer.save(cafe=self.request.user.cafe)
        else:
            serializer.save()


class MenuItemViewSet(viewsets.ModelViewSet):
    """Menu item management viewset"""

    queryset = MenuItem.objects.all()
    serializer_class = serializers.MenuItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'cafe', 'category', 'is_available', 'is_vegetarian',
        'is_vegan', 'is_gluten_free', 'is_in_stock'
    ]
    search_fields = ['name', 'description']

    def get_queryset(self):
        queryset = super().get_queryset().select_related('cafe', 'category')

        cafe_id = self.request.query_params.get('cafe_id')
        if cafe_id:
            queryset = queryset.filter(cafe_id=cafe_id)

        # Filter by dietary preferences
        dietary_filters = []
        if self.request.query_params.get('vegetarian') == 'true':
            dietary_filters.append(Q(is_vegetarian=True))
        if self.request.query_params.get('vegan') == 'true':
            dietary_filters.append(Q(is_vegan=True))
        if self.request.query_params.get('gluten_free') == 'true':
            dietary_filters.append(Q(is_gluten_free=True))

        if dietary_filters:
            combined_filter = dietary_filters[0]
            for filter_q in dietary_filters[1:]:
                combined_filter &= filter_q
            queryset = queryset.filter(combined_filter)

        return queryset

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return super().get_permissions()

    def perform_create(self, serializer):
        # Ensure only cafe admins can create menu items for their cafe
        if self.request.user.is_cafe_admin and self.request.user.cafe:
            serializer.save(cafe=self.request.user.cafe)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def update_stock(self, request, pk=None):
        """Update stock quantity for a menu item"""
        menu_item = self.get_object()
        new_stock = request.data.get('stock_quantity')

        if new_stock is not None:
            try:
                menu_item.stock_quantity = int(new_stock)
                menu_item.save()
                serializer = self.get_serializer(menu_item)
                return Response(serializer.data)
            except ValueError:
                return Response(
                    {'error': 'Invalid stock quantity'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        return Response(
            {'error': 'Stock quantity is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=True, methods=['post'])
    def toggle_availability(self, request, pk=None):
        """Toggle availability of a menu item"""
        menu_item = self.get_object()
        menu_item.is_available = not menu_item.is_available
        menu_item.save()
        serializer = self.get_serializer(menu_item)
        return Response(serializer.data)


class MenuItemImageViewSet(viewsets.ModelViewSet):
    """Menu item image management viewset"""

    queryset = MenuItemImage.objects.all()
    serializer_class = serializers.MenuItemImageSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['menu_item']

    def perform_create(self, serializer):
        # Ensure images can only be added to menu items of the user's cafe
        menu_item = serializer.validated_data['menu_item']
        if (self.request.user.is_cafe_admin and
            self.request.user.cafe == menu_item.cafe):
            serializer.save()
        else:
            raise permissions.PermissionDenied(
                "You can only add images to your cafe's menu items"
            )