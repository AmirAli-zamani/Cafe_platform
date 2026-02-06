from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from cafes.models import Cafe, Table
from menu.models import Category, MenuItem
from branding.models import BrandingTheme


class Command(BaseCommand):
    help = 'Populate sample data for development'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create sample cafe
        cafe, created = Cafe.objects.get_or_create(
            name='کافه نمونه',
            defaults={
                'description': 'یک کافه نمونه برای تست سیستم',
                'address': 'تهران، خیابان ولیعصر',
                'phone_number': '+98 21 12345678',
                'email': 'info@samplecafe.com',
                'latitude': 35.6892,
                'longitude': 51.3890,
                'max_reservation_advance_days': 30,
                'min_reservation_notice_hours': 2,
                'is_active': True,
            }
        )

        if created:
            self.stdout.write(f'Created cafe: {cafe.name}')
        else:
            self.stdout.write(f'Cafe already exists: {cafe.name}')

        # Create cafe admin user
        admin_user, created = User.objects.get_or_create(
            username='cafe_admin',
            defaults={
                'email': 'admin@samplecafe.com',
                'first_name': 'مدیر',
                'last_name': 'کافه',
                'role': User.Role.CAFE_ADMIN,
                'cafe': cafe,
                'phone_number': '+98 912 3456789',
            }
        )

        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(f'Created cafe admin: {admin_user.username}')

        # Create sample customer
        customer, created = User.objects.get_or_create(
            username='customer',
            defaults={
                'email': 'customer@example.com',
                'first_name': 'مشتری',
                'last_name': 'نمونه',
                'role': User.Role.CUSTOMER,
                'phone_number': '+98 912 3456789',
            }
        )

        if created:
            customer.set_password('customer123')
            customer.save()
            self.stdout.write(f'Created customer: {customer.username}')

        # Create sample tables
        tables_data = [
            {'table_number': 'A1', 'capacity': 2, 'section': 'بالکن'},
            {'table_number': 'A2', 'capacity': 4, 'section': 'بالکن'},
            {'table_number': 'B1', 'capacity': 2, 'section': 'سالن اصلی'},
            {'table_number': 'B2', 'capacity': 4, 'section': 'سالن اصلی'},
            {'table_number': 'B3', 'capacity': 6, 'section': 'سالن اصلی'},
            {'table_number': 'C1', 'capacity': 2, 'section': 'پشت بام', 'is_outdoor': True},
        ]

        for table_data in tables_data:
            table, created = Table.objects.get_or_create(
                cafe=cafe,
                table_number=table_data['table_number'],
                defaults=table_data
            )
            if created:
                self.stdout.write(f'Created table: {table}')

        # Create sample categories
        categories_data = [
            {'name': 'نوشیدنی گرم', 'description': 'قهوه، چای و نوشیدنی‌های گرم'},
            {'name': 'نوشیدنی سرد', 'description': 'شیک، اسموتی و نوشیدنی‌های سرد'},
            {'name': 'کیک و دسر', 'description': 'کیک، شیرینی و دسرهای متنوع'},
            {'name': 'غذای اصلی', 'description': 'ساندویچ، سالاد و غذاهای اصلی'},
        ]

        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                cafe=cafe,
                name=cat_data['name'],
                defaults=cat_data
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Create sample menu items
        menu_items_data = [
            {
                'category': categories[0],  # نوشیدنی گرم
                'name': 'اسپرسو',
                'description': 'قهوه اسپرسو اصل ایتالیایی',
                'price': 25.00,
                'stock_quantity': -1,  # unlimited
                'preparation_time_minutes': 5,
            },
            {
                'category': categories[0],  # نوشیدنی گرم
                'name': 'کاپوچینو',
                'description': 'قهوه کاپوچینو با شیر فرم‌گرفته',
                'price': 35.00,
                'stock_quantity': -1,
                'preparation_time_minutes': 8,
            },
            {
                'category': categories[1],  # نوشیدنی سرد
                'name': 'شیک شکلات',
                'description': 'شیک شکلات با شکلات بلژیکی',
                'price': 45.00,
                'stock_quantity': 20,
                'preparation_time_minutes': 10,
            },
            {
                'category': categories[2],  # کیک و دسر
                'name': 'چیزکیک',
                'description': 'چیزکیک کلاسیک با تمشک',
                'price': 55.00,
                'stock_quantity': 10,
                'preparation_time_minutes': 2,
                'is_vegetarian': True,
            },
            {
                'category': categories[3],  # غذای اصلی
                'name': 'ساندویچ BLT',
                'description': 'ساندویچ با بیکن، کاهو و گوجه',
                'price': 65.00,
                'stock_quantity': 15,
                'preparation_time_minutes': 15,
            },
        ]

        for item_data in menu_items_data:
            menu_item, created = MenuItem.objects.get_or_create(
                cafe=cafe,
                name=item_data['name'],
                defaults=item_data
            )
            if created:
                self.stdout.write(f'Created menu item: {menu_item.name}')

        # Create sample branding theme
        theme, created = BrandingTheme.objects.get_or_create(
            cafe=cafe,
            defaults={
                'name': 'تم پیش‌فرض کافه',
                'primary_color': '#8B4513',  # brown
                'secondary_color': '#D2691E',  # chocolate
                'accent_color': '#FF6B35',  # orange
                'success_color': '#28a745',
                'warning_color': '#ffc107',
                'danger_color': '#dc3545',
                'text_primary': '#212529',
                'text_secondary': '#6c757d',
                'text_light': '#f8f9fa',
                'background_primary': '#ffffff',
                'background_secondary': '#f8f9fa',
                'background_dark': '#343a40',
                'font_family_primary': 'Vazir, Tahoma, sans-serif',
                'font_family_heading': 'Vazir, Tahoma, sans-serif',
                'is_active': True,
            }
        )

        if created:
            self.stdout.write(f'Created branding theme: {theme.name}')

        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write('Login credentials:')
        self.stdout.write(f'  Super Admin: admin / admin123')
        self.stdout.write(f'  Cafe Admin: cafe_admin / admin123')
        self.stdout.write(f'  Customer: customer / customer123')