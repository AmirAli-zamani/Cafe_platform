# 📦 راهنمای انتشار پروژه روی GitHub

## پیش‌نیازها

1. **اکانت GitHub** - [github.com](https://github.com) ثبت‌نام کنید
2. **Git** - روی سیستم شما نصب باشد
3. **SSH Key** - برای احراز هویت با GitHub

## مرحله ۱: ایجاد Repository روی GitHub

### گزینه ۱: از طریق وب‌سایت

1. وارد [github.com](https://github.com) شوید
2. روی دکمه **"New repository"** کلیک کنید
3. نام repository را وارد کنید: `cafe-platform`
4. توضیحات اضافه کنید: `Complete SaaS Cafe Management Platform`
5. Repository را **Public** یا **Private** انتخاب کنید
6. ✅ **Add a README file** را **عدم انتخاب کنید** (چون README داریم)
7. ✅ **Add .gitignore** را **عدم انتخاب کنید** (چون .gitignore داریم)
8. روی **"Create repository"** کلیک کنید

### گزینه ۲: از طریق GitHub CLI

```bash
# نصب GitHub CLI (اگر ندارید)
# Ubuntu/Debian
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update
sudo apt install gh

# Login به GitHub
gh auth login

# ایجاد repository
gh repo create cafe-platform --public --description "Complete SaaS Cafe Management Platform"
```

## مرحله ۲: تنظیم Remote و Push

### اضافه کردن Remote Repository

```bash
# در دایرکتوری پروژه
cd /home/amir-s/Pro/cafe_platform

# اضافه کردن remote (URL را با repository خودتان جایگزین کنید)
git remote add origin https://github.com/YOUR_USERNAME/cafe-platform.git

# یا اگر SSH key دارید:
git remote add origin git@github.com:YOUR_USERNAME/cafe-platform.git
```

### Push به GitHub

```bash
# Push branch main
git push -u origin main

# اگر branch دیگری دارید
git checkout develop
git push -u origin develop
```

## مرحله ۳: تنظیمات Repository

### اضافه کردن Topics

در تنظیمات repository (Settings → General):

```
Topics: django, react, saas, cafe-management, restaurant, booking-system, docker, postgresql, redis
```

### اضافه کردن Description

```
A complete SaaS platform for cafe management and reservation system built with Django REST Framework and modern frontend technologies. Features include dynamic branding, payment integration, real-time reservations, and mobile-first responsive design.
```

### اضافه کردن Website

```
https://your-domain.com
```

## مرحله ۴: تنظیمات CI/CD

### GitHub Secrets

برای فعال کردن CI/CD، این Secretها را اضافه کنید:

1. **DOCKER_USERNAME** - Docker Hub username شما
2. **DOCKER_PASSWORD** - Docker Hub password یا access token شما
3. **PRODUCTION_HOST** - IP یا domain سرور production
4. **PRODUCTION_USER** - SSH username برای سرور
5. **PRODUCTION_SSH_KEY** - Private SSH key برای اتصال

### نحوه اضافه کردن Secrets

1. در repository، به **Settings → Secrets and variables → Actions** بروید
2. روی **"New repository secret"** کلیک کنید
3. نام و مقدار secret را وارد کنید

## مرحله ۵: Release اولیه

### ایجاد Release

```bash
# ایجاد tag برای version 1.0.0
git tag -a v1.0.0 -m "Initial release: Complete SaaS Cafe Platform"

# Push tag
git push origin v1.0.0
```

### یا از طریق GitHub Interface

1. به **Releases** در repository بروید
2. روی **"Create a new release"** کلیک کنید
3. **Tag version**: `v1.0.0`
4. **Release title**: `Initial Release`
5. **Description**: توضیحات کامل از ویژگی‌ها
6. فایل‌های release (اختیاری): Docker images, documentation
7. روی **"Publish release"** کلیک کنید

## مرحله ۶: تنظیمات اضافی

### Branch Protection

برای محافظت از branch main:

1. به **Settings → Branches** بروید
2. روی **"Add rule"** کلیک کنید
3. **Branch name pattern**: `main`
4. ✅ **Require pull request reviews** فعال کنید
5. ✅ **Require status checks** فعال کنید
6. ✅ **Include administrators** فعال کنید

### Issues Templates

برای بهبود Issues، templateهای آماده داریم:

```markdown
<!-- .github/ISSUE_TEMPLATE/bug_report.md -->
name: Bug Report
about: Create a report to help us improve
---

**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment**
- OS: [e.g., Ubuntu 20.04]
- Browser [e.g., Chrome 91]
- Version [e.g., v1.0.0]
```

### Wiki و Documentation

1. **GitHub Wiki** را فعال کنید
2. مستندات را از فایل‌های README به Wiki منتقل کنید
3. راهنمای API را اضافه کنید
4. FAQ و Troubleshooting اضافه کنید

## مرحله ۷: پروموت کردن پروژه

### Social Media

- توییتر/لینکدین: پست درباره پروژه
- Reddit: در communityهای مرتبط پست کنید
- Dev.to: مقاله آموزشی بنویسید

### Demo Site

- پروژه را روی Heroku/Vercel deploy کنید
- Live demo برای بازدیدکنندگان

### Community Building

- Discord/Slack community ایجاد کنید
- Issueها را پاسخ دهید
- Pull requestها را review کنید

## چک‌لیست نهایی انتشار

- [ ] Repository روی GitHub ایجاد شده
- [ ] کد push شده
- [ ] README کامل و جذاب
- [ ] License اضافه شده
- [ ] Contributing guidelines نوشته شده
- [ ] CI/CD pipeline تنظیم شده
- [ ] Branch protection فعال
- [ ] Release اولیه ایجاد شده
- [ ] Topics و description اضافه شده
- [ ] Social media پست شده
- [ ] Documentation کامل

## دستورات مفید بعد از انتشار

```bash
# Clone repository (تست)
git clone https://github.com/YOUR_USERNAME/cafe-platform.git
cd cafe-platform

# نصب وابستگی‌ها
pip install -r requirements.txt

# اجرای تست‌ها
python manage.py test

# راه‌اندازی با Docker
docker-compose up -d --build

# مشاهده آمار repository
gh repo view YOUR_USERNAME/cafe-platform
```

---

🎉 **تبریک! پروژه شما با موفقیت منتشر شد!**

حالا می‌توانید:
- Issueها را مدیریت کنید
- Pull requestها را بررسی کنید
- با community در ارتباط باشید
- پروژه را توسعه دهید

**موفق باشید! 🚀**