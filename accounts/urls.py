from django.urls import path
from .views import ProtectedTestView, SendOTPView, VerifyOTPView

urlpatterns = [
    path('send-otp/', SendOTPView.as_view()),
    path('verify-otp/', VerifyOTPView.as_view()),
    path('test-auth/', ProtectedTestView.as_view()),
]
