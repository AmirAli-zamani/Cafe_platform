from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'payments'

router = DefaultRouter()
router.register(r'payments', views.PaymentViewSet)
router.register(r'refunds', views.RefundViewSet)
router.register(r'gateways', views.PaymentGatewayViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('create-reservation-payment/', views.create_reservation_payment, name='create_reservation_payment'),
]