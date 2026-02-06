from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, admin_views

app_name = 'cafes'

router = DefaultRouter()
router.register(r'cafes', views.CafeViewSet)
router.register(r'tables', views.TableViewSet)
router.register(r'working-hours', views.WorkingHoursViewSet)
router.register(r'holidays', views.HolidayViewSet)

# Admin router
admin_router = DefaultRouter()
admin_router.register(r'cafes', admin_views.CafeAdminViewSet, basename='cafe-admin')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/', include(admin_router.urls)),
    path('<int:cafe_id>/analytics/', admin_views.cafe_analytics, name='cafe_analytics'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
]