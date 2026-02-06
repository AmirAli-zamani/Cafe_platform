# کافه پلتفرم - Cafe Platform

پلتفرم SaaS حرفه‌ای مدیریت و رزرو خدمات کافه با معماری ماژولار و Production-Ready

## ویژگی‌ها

### 🏪 مدیریت کافه
- مدیریت منو (دسته‌بندی، قیمت، توضیحات، تصویر، موجودی)
- مدیریت میزها و ظرفیت‌ها
- تعیین ساعات کاری و روزهای تعطیل
- مدیریت رزروها و مشتریان

### 🎨 برندینگ پویا
- شخصی‌سازی کامل ظاهر سایت
- تغییر Color Palette، رنگ متن و اجزای UI
- بارگذاری تصویر یا ویدیو برای پس‌زمینه
- اعمال Real-Time Theme

### 👥 پنل مشتری
- مشاهده کافه و منو
- انتخاب میز، تاریخ و ساعت
- ثبت رزرو و پرداخت بیعانه
- مدیریت رزروها

### 💳 سیستم پرداخت
- ذخیره وضعیت تراکنش
- قابلیت اتصال به درگاه بانکی

### 🎯 UI/UX مدرن
- طراحی SaaS Grade
- رعایت Accessibility و Usability
- Mobile-First و Responsive Design
- انیمیشن‌های میکرو تعامل

## تکنولوژی‌ها

- **Backend**: Django + Django REST Framework
- **Authentication**: JWT Tokens با Role-Based Access
- **Database**: PostgreSQL (توسعه: SQLite)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Deployment**: Gunicorn + Nginx
- **API**: RESTful APIs

## نصب و راه‌اندازی

### پیش‌نیازها
- Python 3.8+
- PostgreSQL (اختیاری برای توسعه)

### نصب

1. کلون کردن پروژه:
```bash
git clone <repository-url>
cd cafe_platform
```

2. ایجاد محیط مجازی:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. نصب وابستگی‌ها:
```bash
pip install -r requirements.txt
```

4. تنظیم متغیرهای محیطی:
```bash
cp .env.example .env
# ویرایش .env با تنظیمات مناسب
```

5. اجرای migrations:
```bash
python manage.py migrate
```

6. ایجاد superuser:
```bash
python manage.py createsuperuser
```

7. اجرای سرور توسعه:
```bash
python manage.py runserver
```

## API Documentation

### Authentication Endpoints

- `POST /api/v1/auth/register/` - ثبت‌نام کاربر
- `POST /api/v1/auth/login/` - ورود کاربر
- `POST /api/v1/auth/logout/` - خروج کاربر
- `POST /api/v1/auth/token/refresh/` - تازه‌سازی توکن

### Cafe Management

- `GET /api/v1/cafes/cafes/` - لیست کافه‌ها
- `POST /api/v1/cafes/cafes/` - ایجاد کافه جدید
- `GET /api/v1/cafes/tables/` - لیست میزها

### Menu Management

- `GET /api/v1/menu/categories/` - لیست دسته‌بندی‌ها
- `GET /api/v1/menu/items/` - لیست آیتم‌های منو

## ساختار پروژه

```
cafe_platform/
├── accounts/          # مدیریت کاربران و احراز هویت
├── cafes/            # مدیریت کافه‌ها و میزها
├── menu/             # مدیریت منو و آیتم‌ها
├── reservations/     # مدیریت رزروها
├── payments/         # مدیریت پرداخت‌ها
├── branding/         # مدیریت برندینگ و تم‌ها
├── cafe_platform/    # تنظیمات اصلی Django
├── static/           # فایل‌های استاتیک
├── media/            # فایل‌های رسانه‌ای
└── templates/        # قالب‌ها
```

## توسعه‌دهندگان

برای مشارکت در توسعه:

1. Fork پروژه
2. ایجاد branch جدید (`git checkout -b feature/AmazingFeature`)
3. commit تغییرات (`git commit -m 'Add some AmazingFeature'`)
4. push به branch (`git push origin feature/AmazingFeature`)
5. ایجاد Pull Request

## لایسنس

این پروژه تحت لایسنس MIT منتشر شده است.