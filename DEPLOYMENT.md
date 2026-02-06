# راهنمای استقرار پلتفرم کافه

## نمای کلی

پلتفرم کافه یک SaaS کامل برای مدیریت کافه‌ها با معماری مدرن Django + React است.

## پیش‌نیازها

- Ubuntu 20.04+ یا CentOS 7+
- Python 3.8+
- PostgreSQL 12+
- Redis 6+
- Nginx
- SSL Certificate (Let's Encrypt)

## نصب سریع

### 1. آماده‌سازی سرور

```bash
# بروزرسانی سیستم
sudo apt update && sudo apt upgrade -y

# نصب پیش‌نیازها
sudo apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx redis-server git

# نصب Node.js برای frontend (اختیاری)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

### 2. تنظیمات PostgreSQL

```bash
# ورود به PostgreSQL
sudo -u postgres psql

# ایجاد کاربر و دیتابیس
CREATE USER cafe_user WITH PASSWORD 'your_secure_password';
CREATE DATABASE cafe_platform OWNER cafe_user;
GRANT ALL PRIVILEGES ON DATABASE cafe_platform TO cafe_user;
\q
```

### 3. تنظیمات Redis

```bash
# Redis باید به صورت خودکار اجرا شود
sudo systemctl enable redis-server
sudo systemctl start redis-server
```

### 4. کلون و تنظیم پروژه

```bash
# کلون پروژه
git clone <repository-url> /var/www/cafe_platform
cd /var/www/cafe_platform

# ایجاد virtual environment
python3 -m venv venv
source venv/bin/activate

# نصب وابستگی‌ها
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

# کپی و تنظیم فایل environment
cp .env.example .env
nano .env  # تنظیم متغیرهای محیطی
```

### 5. تنظیمات Django

```bash
# اجرای migrationها
python manage.py migrate

# جمع‌آوری فایل‌های استاتیک
python manage.py collectstatic --noinput

# ایجاد superuser
python manage.py createsuperuser
```

### 6. تنظیمات Nginx

```bash
# کپی تنظیمات Nginx
sudo cp nginx.conf /etc/nginx/sites-available/cafe_platform

# فعال کردن سایت
sudo ln -sf /etc/nginx/sites-available/cafe_platform /etc/nginx/sites-enabled/

# تست تنظیمات
sudo nginx -t

# راه‌اندازی Nginx
sudo systemctl reload nginx
```

### 7. تنظیمات Gunicorn

```bash
# ایجاد کاربر سیستم
sudo useradd --system --shell /bin/bash --home /var/www/cafe_platform --group www-data cafe

# تنظیم مالکیت فایل‌ها
sudo chown -R cafe:www-data /var/www/cafe_platform

# ایجاد systemd service
sudo cp deploy/gunicorn.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable cafe_platform
sudo systemctl start cafe_platform
```

### 8. تنظیمات SSL (Let's Encrypt)

```bash
# نصب Certbot
sudo apt install -y certbot python3-certbot-nginx

# دریافت گواهی SSL
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# تنظیم تمدید خودکار
sudo crontab -e
# اضافه کردن خط زیر:
# 0 12 * * * /usr/bin/certbot renew --quiet
```

### 9. تنظیمات Firewall

```bash
# تنظیم UFW
sudo ufw allow 'Nginx Full'
sudo ufw allow ssh
sudo ufw --force enable
```

## مانیتورینگ و نگهداری

### لاگ‌ها

```bash
# مشاهده لاگ‌های Django
sudo tail -f /var/log/cafe_platform/django.log

# مشاهده لاگ‌های Nginx
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log

# مشاهده لاگ‌های Gunicorn
sudo journalctl -u cafe_platform -f
```

### مانیتورینگ عملکرد

```bash
# نصب monitoring tools
sudo apt install -y htop iotop nload

# مانیتورینگ Django
python manage.py shell -c "
import psutil
import os
print(f'CPU Usage: {psutil.cpu_percent()}%')
print(f'Memory Usage: {psutil.virtual_memory().percent}%')
print(f'Disk Usage: {psutil.disk_usage("/").percent}%')
"
```

### پشتیبان‌گیری

```bash
# پشتیبان‌گیری از دیتابیس
pg_dump -U cafe_user -h localhost cafe_platform > backup_$(date +%Y%m%d_%H%M%S).sql

# پشتیبان‌گیری از فایل‌های رسانه‌ای
tar -czf media_backup_$(date +%Y%m%d_%H%M%S).tar.gz media/

# پشتیبان‌گیری از تنظیمات
cp .env .env.backup
```

## عیب‌یابی

### مشکلات رایج

#### 1. اتصال به دیتابیس

```bash
# بررسی وضعیت PostgreSQL
sudo systemctl status postgresql

# تست اتصال
psql -U cafe_user -d cafe_platform -h localhost
```

#### 2. مشکلات استاتیک فایل‌ها

```bash
# بررسی دسترسی فایل‌ها
ls -la /var/www/cafe_platform/staticfiles/

# اجرای مجدد collectstatic
python manage.py collectstatic --clear --noinput
```

#### 3. مشکلات Gunicorn

```bash
# بررسی وضعیت service
sudo systemctl status cafe_platform

# مشاهده لاگ‌ها
sudo journalctl -u cafe_platform --no-pager | tail -20

# راه‌اندازی مجدد
sudo systemctl restart cafe_platform
```

#### 4. مشکلات Nginx

```bash
# تست تنظیمات
sudo nginx -t

# راه‌اندازی مجدد
sudo systemctl reload nginx
```

### به‌روزرسانی برنامه

```bash
# توقف سرویس‌ها
sudo systemctl stop cafe_platform

# بروزرسانی کد
cd /var/www/cafe_platform
git pull origin main

# بروزرسانی وابستگی‌ها
source venv/bin/activate
pip install -r requirements.txt

# اجرای migrationها
python manage.py migrate

# جمع‌آوری استاتیک
python manage.py collectstatic --noinput

# راه‌اندازی مجدد
sudo systemctl start cafe_platform
```

## تنظیمات امنیتی

### 1. تنظیمات Firewall پیشرفته

```bash
# فقط اجازه دسترسی SSH از IPهای مشخص
sudo ufw delete allow ssh
sudo ufw allow from your_ip to any port 22

# مسدود کردن دسترسی‌های مشکوک
sudo ufw deny from blocked_ip
```

### 2. تنظیمات Fail2Ban

```bash
sudo apt install -y fail2ban

# تنظیمات برای SSH و Nginx
sudo cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local
sudo nano /etc/fail2ban/jail.local

# فعال کردن jailها
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### 3. تنظیمات SSL پیشرفته

```bash
# تولید Diffie-Hellman parameters
sudo openssl dhparam -out /etc/ssl/certs/dhparam.pem 2048

# تنظیمات SSL در Nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
ssl_prefer_server_ciphers off;
ssl_dhparam /etc/ssl/certs/dhparam.pem;
```

## پشتیبان‌گیری خودکار

### تنظیم Cron Job برای پشتیبان‌گیری

```bash
# ویرایش crontab
sudo crontab -e

# اضافه کردن خطوط زیر برای پشتیبان‌گیری روزانه ساعت 2 صبح
0 2 * * * pg_dump -U cafe_user -h localhost cafe_platform > /var/backups/cafe_platform_$(date +\%Y\%m\%d).sql
0 2 * * * tar -czf /var/backups/media_$(date +\%Y\%m\%d).tar.gz /var/www/cafe_platform/media/
0 2 * * * find /var/backups -name "*.sql" -mtime +30 -delete
0 2 * * * find /var/backups -name "*.tar.gz" -mtime +30 -delete
```

## مانیتورینگ پیشرفته

### تنظیمات Monit

```bash
sudo apt install -y monit

# تنظیمات Monit
sudo nano /etc/monit/monitrc

# اضافه کردن تنظیمات برای نظارت بر سرویس‌ها
check process gunicorn with pidfile /var/run/cafe_platform/gunicorn.pid
    start program = "/bin/systemctl start cafe_platform"
    stop program = "/bin/systemctl stop cafe_platform"

check process nginx with pidfile /var/run/nginx.pid
    start program = "/bin/systemctl start nginx"
    stop program = "/bin/systemctl stop nginx"
```

## پشتیبانی و عیب‌یابی پیشرفته

### ابزارهای دیباگ

```bash
# نصب ابزارهای دیباگ
sudo apt install -y strace lsof htop iotop sysstat

# مانیتورینگ real-time
htop
iotop
nload

# دیباگ اتصالات شبکه
netstat -tlnp
ss -tlnp
```

### لاگ‌های پیشرفته

```bash
# تنظیم logrotate برای لاگ‌های برنامه
sudo nano /etc/logrotate.d/cafe_platform

/var/log/cafe_platform/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
    postrotate
        systemctl reload cafe_platform
    endscript
}
```

## چک‌لیست نهایی استقرار

- [ ] سرور آماده و بروزرسانی شده
- [ ] PostgreSQL نصب و تنظیم شده
- [ ] Redis نصب و در حال اجرا
- [ ] پروژه کلون و تنظیم شده
- [ ] Virtual environment ایجاد شده
- [ ] وابستگی‌های Python نصب شده
- [ ] متغیرهای محیطی تنظیم شده
- [ ] Migrationها اجرا شده
- [ ] فایل‌های استاتیک جمع‌آوری شده
- [ ] Superuser ایجاد شده
- [ ] Gunicorn تنظیم و اجرا شده
- [ ] Nginx تنظیم و اجرا شده
- [ ] گواهی SSL نصب شده
- [ ] Firewall تنظیم شده
- [ ] مانیتورینگ فعال شده
- [ ] پشتیبان‌گیری تنظیم شده
- [ ] عملکرد تست شده

## تماس با پشتیبانی

در صورت بروز مشکل، لطفا موارد زیر را ارائه دهید:
- خروجی دستورات `systemctl status`
- لاگ‌های مرتبط از `/var/log/`
- خروجی `python manage.py check`
- تنظیمات Nginx و Gunicorn