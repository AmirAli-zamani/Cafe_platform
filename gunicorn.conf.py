# Gunicorn configuration for Cafe Platform

import multiprocessing
import os

# Server socket
bind = "127.0.0.1:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50
timeout = 30
keepalive = 2

# Restart workers after this many requests, default 100
max_requests = 1000

# Logging
loglevel = 'info'
accesslog = '/var/log/cafe_platform/access.log'
errorlog = '/var/log/cafe_platform/error.log'
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = 'cafe_platform'

# Server mechanics
preload_app = True
pidfile = '/var/run/cafe_platform/gunicorn.pid'
user = 'www-data'
group = 'www-data'
tmp_upload_dir = None

# Application
pythonpath = '/home/amir-s/Pro/cafe_platform'
chdir = '/home/amir-s/Pro/cafe_platform'

# SSL (uncomment when SSL certificates are available)
# keyfile = '/path/to/ssl/private.key'
# certfile = '/path/to/ssl/certificate.crt'

# Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafe_platform.settings')

# Raw environment variables
raw_env = [
    'DJANGO_SETTINGS_MODULE=cafe_platform.settings',
    'PYTHONPATH=/home/amir-s/Pro/cafe_platform',
]