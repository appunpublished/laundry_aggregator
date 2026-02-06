from rest_framework import serializers
from .models import Service, VendorService


class ServiceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ('id', 'name')


class VendorServiceCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorService
        fields = ('id', 'service', 'pricing_type', 'price', 'is_active')

    def validate(self, attrs):
        pricing_type = attrs.get('pricing_type')
        price = attrs.get('price')

        if price <= 0:
            raise serializers.ValidationError("Price must be greater than zero")

        if pricing_type not in ['PER_KG', 'PER_ITEM']:
            raise serializers.ValidationError("Invalid pricing type")

        return attrs


class VendorServiceListSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='service.name', read_only=True)

    class Meta:
        model = VendorService
        fields = (
            'id',
            'service',
            'service_name',
            'pricing_type',
            'price',
            'is_active'
        )
