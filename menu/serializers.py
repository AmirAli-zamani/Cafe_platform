from rest_framework import serializers
from django.core.validators import MinValueValidator
from .models import Category, MenuItem, MenuItemImage


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ['cafe']

    def get_item_count(self, obj):
        return obj.items.filter(is_available=True).count()

    def validate_name(self, value):
        """Ensure category name is unique within cafe"""
        cafe = self.context['request'].user.cafe if hasattr(self.context.get('request'), 'user') and self.context['request'].user.is_cafe_admin else None
        if cafe and Category.objects.filter(cafe=cafe, name=value).exclude(pk=self.instance.pk if self.instance else None).exists():
            raise serializers.ValidationError("A category with this name already exists in your cafe.")
        return value


class MenuItemImageSerializer(serializers.ModelSerializer):
    """Serializer for MenuItemImage model"""

    class Meta:
        model = MenuItemImage
        fields = '__all__'
        read_only_fields = ['menu_item']


class MenuItemSerializer(serializers.ModelSerializer):
    """Serializer for MenuItem model"""

    cafe_name = serializers.CharField(source='cafe.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    additional_images = MenuItemImageSerializer(many=True, read_only=True)
    is_in_stock = serializers.BooleanField(read_only=True)
    formatted_price = serializers.CharField(read_only=True)

    class Meta:
        model = MenuItem
        fields = '__all__'
        read_only_fields = ['cafe']

    def validate_price(self, value):
        """Ensure price is positive"""
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value

    def validate_stock_quantity(self, value):
        """Ensure stock quantity is not negative"""
        if value < -1:  # -1 means unlimited
            raise serializers.ValidationError("Stock quantity cannot be less than -1.")
        return value

    def validate(self, attrs):
        """Validate menu item data"""
        category = attrs.get('category')
        if category and hasattr(self.context.get('request'), 'user'):
            user = self.context['request'].user
            if user.is_cafe_admin and user.cafe != category.cafe:
                raise serializers.ValidationError("You can only create menu items for your cafe.")

        return attrs