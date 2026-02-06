from rest_framework import serializers
from .models import Order, OrderStatusLog
from vendors.models import VendorService


class OrderCreateSerializer(serializers.ModelSerializer):
    vendor_service = serializers.PrimaryKeyRelatedField(
        queryset=VendorService.objects.filter(is_active=True)
    )

    class Meta:
        model = Order
        fields = (
            'vendor_service',
            'estimated_quantity',
            'pickup_address',
            'pickup_slot',
        )

    def validate_estimated_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero")
        return value


class OrderListSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source='vendor.shop_name', read_only=True)
    service_name = serializers.CharField(source='vendor_service.service.name', read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'status',
            'vendor_name',
            'service_name',
            'estimated_quantity',
            'estimated_price',
            'created_at',
        )


class OrderStatusUpdateSerializer(serializers.Serializer):
    next_status = serializers.CharField()



class OrderStatusLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusLog
        fields = ('status', 'changed_at')


class CustomerOrderDetailSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source='vendor.shop_name', read_only=True)
    service_name = serializers.CharField(source='vendor_service.service.name', read_only=True)
    status_logs = OrderStatusLogSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'status',
            'vendor_name',
            'service_name',
            'estimated_quantity',
            'estimated_price',
            'final_quantity',
            'final_price',
            'pickup_address',
            'pickup_slot',
            'created_at',
            'status_logs',
        )
