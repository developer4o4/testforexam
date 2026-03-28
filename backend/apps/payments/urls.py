from django.urls import path
from .views import StartTestAPIView, payme_callback, TestAccessAPIView, CheckPaymentAPIView

urlpatterns = [
    path('start-test/<slug:slug>/', StartTestAPIView.as_view()),
    path('payme/callback/', payme_callback),
    path('test-access/<int:user_test_id>/', TestAccessAPIView.as_view()),
    path('check-payment/<int:payment_id>/', CheckPaymentAPIView.as_view()),
]