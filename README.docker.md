# راهنمای Docker - پلتفرم کافه

این راهنما نحوه اجرای پلتفرم کافه با استفاده از Docker و Docker Compose را توضیح می‌دهد.

## پیش‌نیازها

- Docker 20.10+
- Docker Compose 2.0+

## راه‌اندازی سریع (Development)

### 1. کلون پروژه و تنظیمات اولیه

```bash
git clone <repository-url>
cd cafe_platform

# کپی فایل environment
cp .env.docker .env

# ساخت و اجرای containerها
docker-compose up -d --build
```

### 2. اجرای migrationها

```bash
# ورود به container app
docker-compose exec app bash

# اجرای migrationها
python manage.py migrate

# ایجاد superuser
python manage.py createsuperuser

# بارگذاری داده‌های نمونه (اختیاری)
python manage.py populate_sample_data
```

### 3. دسترسی به برنامه

- **وب‌سایت**: http://localhost:8000
- **پنل مدیریت**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/v1/
- **pgAdmin**: http://localhost:5050 (اگر فعال باشد)
- **Redis Commander**: http://localhost:8081 (اگر فعال باشد)

## محیط‌های مختلف

### Development (پیش‌فرض)

```bash
# راه‌اندازی با override development
docker-compose up -d

# یا با فایل مشخص
docker-compose -f docker-compose.dev.yml up -d
```

### Production

```bash
# تنظیم متغیرهای محیطی
cp .env.example .env
# ویرایش .env با تنظیمات production

# راه‌اندازی
docker-compose -f docker-compose.prod.yml up -d --build
```

### Testing

```bash
# اجرای تست‌ها
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# یا برای CI/CD
docker-compose -f docker-compose.ci.yml up --abort-on-container-exit
```

## مدیریت Containerها

### مشاهده وضعیت

```bash
# مشاهده containerهای در حال اجرا
docker-compose ps

# مشاهده لاگ‌ها
docker-compose logs -f

# مشاهده لاگ‌های یک سرویس خاص
docker-compose logs -f app
```

### ورود به Container

```bash
# ورود به Django container
docker-compose exec app bash

# ورود به PostgreSQL
docker-compose exec db psql -U cafe_user -d cafe_platform

# ورود به Redis
docker-compose exec redis redis-cli
```

### مدیریت داده‌ها

```bash
# توقف و حذف همه چیز
docker-compose down -v

# فقط توقف
docker-compose down

# شروع مجدد
docker-compose up -d

# بازسازی containerها
docker-compose up -d --build
```

## تنظیمات پیشرفته

### Environment Variables

فایل‌های `.env` مختلف برای محیط‌های مختلف:

- `.env.docker` - Development با Docker
- `.env` - Production
- `.env.test` - Testing

### Volumes

```yaml
volumes:
  postgres_data:    # داده‌های PostgreSQL
  redis_data:       # داده‌های Redis
  staticfiles:      # فایل‌های استاتیک
  media:           # فایل‌های رسانه‌ای
```

### Networks

```yaml
networks:
  cafe_network:     # شبکه داخلی containerها
```

## عیب‌یابی

### مشکلات رایج

#### 1. Port درگیر است

```bash
# بررسی پورت‌ها
lsof -i :8000

# تغییر پورت در docker-compose.override.yml
services:
  app:
    ports:
      - "8001:8000"
```

#### 2. Migration خطا

```bash
# اجرای مجدد migrationها
docker-compose exec app python manage.py migrate --run-syncdb

# یا reset کامل
docker-compose down -v
docker-compose up -d --build
```

#### 3. Static files بارگذاری نمی‌شوند

```bash
# جمع‌آوری مجدد static files
docker-compose exec app python manage.py collectstatic --noinput --clear
```

#### 4. Database connection خطا

```bash
# بررسی وضعیت PostgreSQL
docker-compose logs db

# راه‌اندازی مجدد database
docker-compose restart db
```

### Debug Mode

```bash
# اجرای با debug
docker-compose exec app python manage.py runserver 0.0.0.0:8000 --verbosity=2

# یا ورود به shell
docker-compose exec app bash
```

## CI/CD با Docker

### GitHub Actions مثال

```yaml
name: CI/CD

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Build and test
      run: |
        docker-compose -f docker-compose.ci.yml up --abort-on-container-exit

    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

### Deployment با Docker

```bash
# Build image
docker build -f Dockerfile.prod -t cafe-platform:latest .

# Push to registry
docker tag cafe-platform:latest your-registry/cafe-platform:latest
docker push your-registry/cafe-platform:latest

# Deploy
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```

## مانیتورینگ

### Health Checks

```bash
# بررسی سلامت همه سرویس‌ها
docker-compose ps

# Health check خاص
curl http://localhost:8000/health/
```

### Resource Usage

```bash
# مصرف منابع
docker stats

# لاگ‌های nginx
docker-compose logs nginx
```

## امنیت

### Production Security

1. **Environment Variables**: هرگز secretها را در کد قرار ندهید
2. **Network Security**: استفاده از internal networks
3. **Updates**: Regular updates برای base images
4. **Secrets**: استفاده از Docker secrets در production

### SSL/TLS

```bash
# تولید self-signed certificate برای development
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes

# کپی به nginx/ssl/
cp cert.pem docker/nginx/ssl/
cp key.pem docker/nginx/ssl/
```

## بهینه‌سازی عملکرد

### Production Optimizations

```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
```

### Database Optimization

```sql
-- ایجاد indexes در init.sql
CREATE INDEX CONCURRENTLY idx_reservations_date ON reservations_reservation (reservation_date);
CREATE INDEX CONCURRENTLY idx_payments_status ON payments_payment (status);
```

## پشتیبانی

برای مشکلات Docker:

1. **لاگ‌ها را چک کنید**: `docker-compose logs`
2. **Containerها را بازرسی کنید**: `docker inspect <container>`
3. **Resources را مانیتور کنید**: `docker stats`
4. **Volumes را چک کنید**: `docker volume ls`

## ساختار فایل‌ها

```
cafe_platform/
├── Dockerfile                 # Production image
├── Dockerfile.prod           # Optimized production image
├── Dockerfile.ci             # CI/CD image
├── docker-compose.yml        # Development orchestration
├── docker-compose.prod.yml   # Production orchestration
├── docker-compose.test.yml   # Testing orchestration
├── docker-compose.ci.yml     # CI/CD orchestration
├── docker-compose.override.yml # Development overrides
├── docker/
│   ├── nginx/
│   │   ├── prod.conf        # Nginx production config
│   │   └── ssl/            # SSL certificates
│   └── postgres/
│       └── init.sql         # Database initialization
└── .env.docker              # Docker environment template
```