from django.contrib import admin

from payments.models import Payment
from .models import Order, OrderStatusLog


class PaymentInline(admin.StackedInline):
    model = Payment
    can_delete = False
    readonly_fields = (
        'amount',
        'status',
        'escrow_status',
        'gateway',
        'gateway_order_id',
        'gateway_payment_id',
        'created_at',
    )

class OrderStatusLogInline(admin.TabularInline):
    model = OrderStatusLog
    extra = 0
    readonly_fields = ('status', 'changed_at', 'changed_by')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer',
        'vendor',
        'status',
        'estimated_price',
        'created_at'
    )

    list_filter = ('status', 'vendor')
    search_fields = ('id', 'customer__mobile')
    inlines = [OrderStatusLogInline, PaymentInline]


@admin.register(OrderStatusLog)
class OrderStatusLogAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'changed_at')




