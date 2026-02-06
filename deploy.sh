#!/bin/bash

# Cafe Platform Deployment Script
# This script sets up the production environment

set -e

echo "🚀 Starting Cafe Platform deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="/home/amir-s/Pro/cafe_platform"
VENV_DIR="$PROJECT_DIR/venv"
USER="amir-s"
GROUP="amir-s"

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   echo -e "${RED}This script should not be run as root${NC}"
   exit 1
fi

# Update system packages
echo -e "${YELLOW}Updating system packages...${NC}"
sudo apt update
sudo apt upgrade -y

# Install required packages
echo -e "${YELLOW}Installing required packages...${NC}"
sudo apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx redis-server

# Install Python packages
echo -e "${YELLOW}Installing Python packages...${NC}"
cd "$PROJECT_DIR"
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

# Setup PostgreSQL
echo -e "${YELLOW}Setting up PostgreSQL...${NC}"
sudo -u postgres createuser --createdb "$USER" || true
sudo -u postgres createdb -O "$USER" cafe_platform || true

# Collect static files
echo -e "${YELLOW}Collecting static files...${NC}"
python manage.py collectstatic --noinput

# Run migrations
echo -e "${YELLOW}Running database migrations...${NC}"
python manage.py migrate

# Create superuser if it doesn't exist
echo -e "${YELLOW}Creating superuser...${NC}"
echo "from accounts.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@cafeplatform.com', 'admin123')
" | python manage.py shell

# Setup directories
echo -e "${YELLOW}Setting up directories...${NC}"
sudo mkdir -p /var/log/cafe_platform
sudo mkdir -p /var/run/cafe_platform
sudo mkdir -p /var/www/cafe_platform/static
sudo mkdir -p /var/www/cafe_platform/media

sudo chown -R "$USER:$GROUP" /var/log/cafe_platform
sudo chown -R "$USER:$GROUP" /var/run/cafe_platform
sudo chown -R "$USER:$GROUP" /var/www/cafe_platform

# Copy static files
echo -e "${YELLOW}Copying static files...${NC}"
sudo cp -r staticfiles/* /var/www/cafe_platform/static/

# Setup systemd service
echo -e "${YELLOW}Setting up systemd service...${NC}"
sudo tee /etc/systemd/system/cafe_platform.service > /dev/null <<EOF
[Unit]
Description=Cafe Platform Django Application
After=network.target postgresql.service

[Service]
User=$USER
Group=$GROUP
WorkingDirectory=$PROJECT_DIR
Environment="PATH=$VENV_DIR/bin"
Environment="DJANGO_SETTINGS_MODULE=cafe_platform.settings"
ExecStart=$VENV_DIR/bin/gunicorn --config gunicorn.conf.py cafe_platform.wsgi:application
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable cafe_platform
sudo systemctl start cafe_platform

# Setup Nginx
echo -e "${YELLOW}Setting up Nginx...${NC}"
sudo cp nginx.conf /etc/nginx/sites-available/cafe_platform
sudo ln -sf /etc/nginx/sites-available/cafe_platform /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Setup firewall
echo -e "${YELLOW}Setting up firewall...${NC}"
sudo ufw allow 'Nginx Full'
sudo ufw --force enable

# Setup SSL with Let's Encrypt (optional)
read -p "Do you want to setup SSL with Let's Encrypt? (y/n): " setup_ssl
if [[ $setup_ssl =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Setting up SSL...${NC}"
    sudo apt install -y certbot python3-certbot-nginx
    sudo certbot --nginx -d your-domain.com -d www.your-domain.com
fi

# Final checks
echo -e "${YELLOW}Running final checks...${NC}"
sudo systemctl status cafe_platform --no-pager
sudo systemctl status nginx --no-pager

echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo ""
echo "Application is running at: http://your-domain.com"
echo "Admin panel: http://your-domain.com/admin/"
echo "API endpoints: http://your-domain.com/api/v1/"
echo ""
echo "Superuser credentials:"
echo "Username: admin"
echo "Password: admin123"
echo ""
echo "Don't forget to:"
echo "1. Update ALLOWED_HOSTS in settings.py"
echo "2. Configure email settings"
echo "3. Set up monitoring"
echo "4. Configure backups"