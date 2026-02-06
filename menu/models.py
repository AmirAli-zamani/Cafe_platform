from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from cafes.models import Cafe


class Category(models.Model):
    """Menu category model"""

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='categories',
        verbose_name=_('Cafe')
    )

    name = models.CharField(max_length=100, verbose_name=_('Category Name'))
    description = models.TextField(blank=True, verbose_name=_('Description'))

    # Display order
    display_order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Display Order')
    )

    # Status
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['display_order', 'name']
        unique_together = ['cafe', 'name']

    def __str__(self):
        return f"{self.cafe.name} - {self.name}"


class MenuItem(models.Model):
    """Menu item model"""

    cafe = models.ForeignKey(
        Cafe,
        on_delete=models.CASCADE,
        related_name='menu_items',
        verbose_name=_('Cafe')
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('Category')
    )

    name = models.CharField(max_length=200, verbose_name=_('Item Name'))
    description = models.TextField(blank=True, verbose_name=_('Description'))

    # Pricing
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name=_('Price')
    )

    # Images
    image = models.ImageField(
        upload_to='menu_items/',
        blank=True,
        null=True,
        verbose_name=_('Image')
    )

    # Inventory
    stock_quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(-1)],  # -1 means unlimited
        verbose_name=_('Stock Quantity')
    )

    # Status
    is_available = models.BooleanField(default=True, verbose_name=_('Is Available'))
    is_vegetarian = models.BooleanField(default=False, verbose_name=_('Vegetarian'))
    is_vegan = models.BooleanField(default=False, verbose_name=_('Vegan'))
    is_gluten_free = models.BooleanField(default=False, verbose_name=_('Gluten Free'))

    # Nutritional info (optional)
    calories = models.PositiveIntegerField(null=True, blank=True, verbose_name=_('Calories'))
    preparation_time_minutes = models.PositiveIntegerField(
        default=15,
        verbose_name=_('Preparation Time (minutes)')
    )

    # Display order within category
    display_order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Display Order')
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Menu Item')
        verbose_name_plural = _('Menu Items')
        ordering = ['category__display_order', 'display_order', 'name']

    def __str__(self):
        return f"{self.category.name} - {self.name}"

    @property
    def is_in_stock(self):
        """Check if item is in stock"""
        return self.stock_quantity > 0 or self.stock_quantity == -1  # -1 means unlimited

    @property
    def formatted_price(self):
        """Return formatted price with currency"""
        return f"${self.price}"


class MenuItemImage(models.Model):
    """Additional images for menu items"""

    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE,
        related_name='additional_images',
        verbose_name=_('Menu Item')
    )

    image = models.ImageField(
        upload_to='menu_item_images/',
        verbose_name=_('Image')
    )

    alt_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Alt Text')
    )

    display_order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Display Order')
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Menu Item Image')
        verbose_name_plural = _('Menu Item Images')
        ordering = ['display_order']

    def __str__(self):
        return f"{self.menu_item.name} - Image {self.display_order}"
