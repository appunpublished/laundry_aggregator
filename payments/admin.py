from django.contrib import admin
from .models import Payment, VendorWallet, VendorWalletTransaction


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'order',
        'amount',
        'status',
        'escrow_status',
        'gateway'
    )
    list_filter = ('status', 'escrow_status', 'gateway')
    search_fields = ('order__id',)



@admin.register(VendorWallet)
class VendorWalletAdmin(admin.ModelAdmin):
    list_display = ('vendor', 'balance')


@admin.register(VendorWalletTransaction)
class VendorWalletTransactionAdmin(admin.ModelAdmin):
    list_display = ('wallet', 'txn_type', 'amount', 'reference', 'created_at')
    list_filter = ('txn_type',)