from rest_framework import serializers
from .models import Vendor, VendorService


class VendorCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = [
            'shop_name',
            'address',
            'city',
            'pincode'
        ]


class VendorDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = '__all__'



class PublicVendorServiceSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source="service.name")
    vendor_name = serializers.CharField(source="vendor.shop_name")

    class Meta:
        model = VendorService
        fields = (
            "id",
            "service_name",
            "vendor_name",
            "price",
            "pricing_type",
        )