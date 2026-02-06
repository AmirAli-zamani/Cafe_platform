# راهنمای مشارکت - پلتفرم کافه

از علاقه شما به مشارکت در این پروژه سپاسگزاریم! 🎉

## چگونه مشارکت کنیم

### 1. آماده‌سازی محیط توسعه

```bash
# کلون پروژه
git clone https://github.com/your-username/cafe-platform.git
cd cafe-platform

# راه‌اندازی با Docker
cp .env.docker .env
docker-compose up -d --build

# یا راه‌اندازی دستی
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### 2. ایجاد Issue

قبل از شروع کار، لطفاً:

1. **Issue موجود را چک کنید** تا مطمئن شوید مشکل تکراری نیست
2. **Issue جدید ایجاد کنید** و جزئیات کامل را توضیح دهید
3. **انتظار تأیید نگه دارید** قبل از شروع کار

### 3. ایجاد Branch

```bash
# برای ویژگی جدید
git checkout -b feature/amazing-feature

# برای رفع باگ
git checkout -b fix/bug-description

# برای بهبودها
git checkout -b enhancement/improvement-name
```

### 4. توسعه و تست

```bash
# اجرای تست‌ها
python manage.py test

# یا با Docker
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# بررسی کد
python manage.py check --deploy

# جمع‌آوری static files
python manage.py collectstatic --noinput
```

### 5. Commit و Push

```bash
# اضافه کردن تغییرات
git add .

# commit با پیام مناسب
git commit -m "feat: add amazing new feature

- Add feature X
- Improve performance Y
- Fix bug Z

Closes #123"

# push به branch
git push origin feature/amazing-feature
```

### 6. ایجاد Pull Request

1. **PR ایجاد کنید** از branch خود به `main`
2. **عنوان واضح** انتخاب کنید
3. **توضیح کامل** از تغییرات بدهید
4. **مرجع Issue** را ذکر کنید
5. **تست‌ها** را اجرا کرده باشید
6. **انتظار review** بمانید

## استانداردها و قوانین

### 📝 Conventional Commits

```bash
# Feature
feat: add user authentication

# Fix
fix: resolve memory leak in image upload

# Documentation
docs: update API documentation

# Style
style: format code with black

# Refactor
refactor: simplify user model

# Test
test: add unit tests for payment service

# Chore
chore: update dependencies
```

### 🐍 Python Code Style

- **Black** برای formatting
- **isort** برای import sorting
- **flake8** برای linting
- **mypy** برای type checking

```bash
# نصب ابزارها
pip install black isort flake8 mypy

# اجرای ابزارها
black .
isort .
flake8 .
mypy .
```

### 📋 Pull Request Template

```markdown
## Description
Brief description of the changes made.

## Type of Change
- [ ] Bug fix (non-breaking change)
- [ ] New feature (non-breaking change)
- [ ] Breaking change
- [ ] Documentation update

## Checklist
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] Code follows style guidelines
- [ ] Commit messages are clear
- [ ] No breaking changes

## Screenshots (if applicable)
Add screenshots to show the changes.

## Additional Notes
Any additional information or context.
```

### 🧪 Testing Guidelines

```python
# مثال Unit Test
from django.test import TestCase
from django.contrib.auth import get_user_model

class UserModelTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_user_creation(self):
        self.assertEqual(self.user.username, 'testuser')
        self.assertTrue(self.user.check_password('testpass123'))
```

### 🔒 Security Guidelines

- **هرگز secretها را commit نکنید**
- **Input validation** همیشه انجام شود
- **SQL injection** را با استفاده از ORM جلوگیری کنید
- **XSS protection** با template escaping
- **CSRF protection** فعال باشد

### 📚 Documentation

- **README** را برای ویژگی‌های جدید بروز کنید
- **API documentation** کامل باشد
- **Code comments** برای توابع پیچیده
- **Type hints** برای پارامترها

## ساختار پروژه

```
cafe_platform/
├── accounts/          # مدیریت کاربران
├── cafes/            # مدیریت کافه‌ها
├── menu/             # مدیریت منو
├── reservations/     # سیستم رزرو
├── payments/         # سیستم پرداخت
├── branding/         # برندینگ پویا
├── cafe_platform/    # تنظیمات اصلی
├── static/           # فایل‌های frontend
├── templates/        # قالب‌ها
├── docker/           # تنظیمات Docker
└── docs/             # مستندات
```

## محیط‌های توسعه

### Local Development

```bash
# راه‌اندازی کامل
docker-compose up -d

# فقط backend
python manage.py runserver

# فقط frontend (اگر جدا باشد)
npm run dev
```

### Docker Development

```bash
# Development mode
docker-compose -f docker-compose.dev.yml up -d

# با pgAdmin و Redis Commander
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d
```

## نکات مهم

### 🔄 Git Workflow

1. **همیشه از main pull بگیرید** قبل از شروع کار
2. **Branch خود را بروز نگه دارید** با rebase
3. **Merge conflict** را به موقع حل کنید
4. **Squash commits** قبل از merge به main

### 🚨 Breaking Changes

- تغییرات breaking را در PR عنوان کنید
- Migration files برای تغییرات database
- بروزرسانی documentation
- اطلاع‌رسانی به تیم

### 📊 Performance

- Database queryها را optimize کنید
- N+1 query problem را حل کنید
- Caching strategy مناسب انتخاب کنید
- Image optimization انجام دهید

### 🎨 UI/UX

- Mobile-first approach
- Accessibility standards رعایت شود
- Loading states اضافه کنید
- Error handling مناسب

## ارتباط با تیم

- **Issues**: برای گزارش باگ و درخواست ویژگی
- **Discussions**: برای سوالات عمومی
- **Slack/Teams**: برای ارتباط روزانه
- **Email**: برای مسائل حساس

## پاداش مشارکت‌کنندگان

- ⭐ ستاره دادن به repository شما
- 📝 ذکر نام شما در contributors
- 🎁 ارسال swag (اگر اسپانسر داشته باشیم)
- 🏆 badge ویژه برای مشارکت‌کنندگان فعال

---

**سپاس از مشارکت شما در پلتفرم کافه! ☕**

با هر مشارکت، این پروژه بهتر می‌شود و به جامعه کمک بیشتری می‌کند.