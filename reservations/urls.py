from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'reservations'

router = DefaultRouter()
router.register(r'reservations', views.ReservationViewSet)
router.register(r'waitlist', views.WaitlistViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('create/', views.create_reservation, name='create_reservation'),
]