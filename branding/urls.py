from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'branding'

router = DefaultRouter()
router.register(r'themes', views.BrandingThemeViewSet)
router.register(r'assets', views.BrandingAssetViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('cafes/<int:cafe_id>/active-theme/', views.get_active_theme, name='active_theme'),
    path('cafes/<int:cafe_id>/theme-css/', views.get_theme_css, name='theme_css'),
]