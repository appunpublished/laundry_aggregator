from django.shortcuts import render

# Create your views here.
import random
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, OTP
from .serializers import SendOTPSerializer, VerifyOTPSerializer


class SendOTPView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        mobile = serializer.validated_data['mobile']
        role = serializer.validated_data['role']

        code = str(random.randint(100000, 999999))

        OTP.objects.create(
            mobile=mobile,
            code=code
        )

        # DEV ONLY – log OTP
        print(f"OTP for {mobile}: {code}")

        return Response({"success": True}, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    permission_classes = []

    def post(self, request):
        print("REQUEST DATA:", request.data)
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        mobile = serializer.validated_data['mobile']
        otp_code = serializer.validated_data['otp']

        otp = OTP.objects.filter(
            mobile=mobile,
            code=otp_code,
            is_used=False,
            created_at__gte=timezone.now() - timedelta(minutes=5)
        ).first()

        if not otp:
            return Response(
                {"error": "Invalid or expired OTP"},
                status=status.HTTP_400_BAD_REQUEST
            )

        otp.is_used = True
        otp.save()

        user, created = User.objects.get_or_create(
            mobile=mobile,
            defaults={'role': User.Roles.CUSTOMER}
        )

        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "role": user.role,
            "is_new_user": created
        })


class ProtectedTestView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "message": "You are authenticated",
            "user": request.user.mobile,
            "role": request.user.role
        })