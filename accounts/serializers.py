from rest_framework import serializers
from .models import User


class SendOTPSerializer(serializers.Serializer):
    mobile = serializers.CharField(max_length=15)
    role = serializers.ChoiceField(choices=User.Roles.choices)


class VerifyOTPSerializer(serializers.Serializer):
    mobile = serializers.CharField(max_length=15)
    otp = serializers.CharField(max_length=6)
