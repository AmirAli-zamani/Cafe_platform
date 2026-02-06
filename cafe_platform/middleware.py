"""
Custom middleware for Cafe Platform
"""

import time
import logging
from django.conf import settings
from django.http import JsonResponse
from django.core.cache import cache
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class RateLimitingMiddleware(MiddlewareMixin):
    """
    Rate limiting middleware to prevent abuse
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limits = {
            'default': {'requests': 100, 'window': 60},  # 100 requests per minute
            'auth': {'requests': 5, 'window': 60},       # 5 auth attempts per minute
            'api': {'requests': 1000, 'window': 3600},   # 1000 API calls per hour
        }

    def __call__(self, request):
        # Skip rate limiting for admin and static files
        if request.path.startswith('/admin/') or request.path.startswith('/static/'):
            return self.get_response(request)

        client_ip = self.get_client_ip(request)
        endpoint_type = self.get_endpoint_type(request)

        if not self.check_rate_limit(client_ip, endpoint_type):
            return JsonResponse({
                'error': 'Too many requests. Please try again later.',
                'retry_after': self.rate_limits[endpoint_type]['window']
            }, status=429)

        response = self.get_response(request)

        # Log suspicious activity
        if response.status_code in [400, 401, 403]:
            self.log_suspicious_activity(request, response.status_code)

        return response

    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def get_endpoint_type(self, request):
        """Determine endpoint type for rate limiting"""
        if request.path.startswith('/api/v1/auth/'):
            return 'auth'
        elif request.path.startswith('/api/v1/'):
            return 'api'
        return 'default'

    def check_rate_limit(self, client_ip, endpoint_type):
        """Check if request is within rate limits"""
        cache_key = f"rate_limit:{client_ip}:{endpoint_type}"
        limits = self.rate_limits[endpoint_type]

        # Get current request count
        current_count = cache.get(cache_key, 0)

        if current_count >= limits['requests']:
            return False

        # Increment counter
        cache.set(cache_key, current_count + 1, limits['window'])
        return True


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Add security headers to responses
    """

    def __call__(self, request):
        response = self.get_response(request)

        # Security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'

        # Content Security Policy
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://fonts.googleapis.com; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https://api.example.com;"
        )
        response['Content-Security-Policy'] = csp

        return response


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Log all requests for monitoring and debugging
    """

    def __call__(self, request):
        start_time = time.time()

        response = self.get_response(request)

        duration = time.time() - start_time

        # Log request details
        logger.info(
            f'{request.method} {request.path} {response.status_code} '
            f'{duration:.3f}s {self.get_client_ip(request)}'
        )

        # Log slow requests
        if duration > 1.0:  # More than 1 second
            logger.warning(
                f'SLOW REQUEST: {request.method} {request.path} took {duration:.3f}s'
            )

        return response

    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')


class APIVersioningMiddleware(MiddlewareMixin):
    """
    API versioning middleware
    """

    def __call__(self, request):
        # Add API version to request
        if request.path.startswith('/api/'):
            request.api_version = 'v1'

        return self.get_response(request)


class MaintenanceModeMiddleware(MiddlewareMixin):
    """
    Maintenance mode middleware
    """

    def __call__(self, request):
        # Check if maintenance mode is enabled
        if cache.get('maintenance_mode') and not request.path.startswith('/admin/'):
            return JsonResponse({
                'error': 'Service is temporarily unavailable for maintenance',
                'maintenance': True
            }, status=503)

        return self.get_response(request)