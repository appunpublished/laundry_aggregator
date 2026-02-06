from django.contrib import admin
from .models import Vendor,Service, VendorService


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'city', 'is_approved', 'is_active')
    list_filter = ('is_approved', 'is_active', 'city')
    search_fields = ('shop_name',)



@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)


@admin.register(VendorService)
class VendorServiceAdmin(admin.ModelAdmin):
    list_display = ('vendor', 'service', 'pricing_type', 'price', 'is_active')
    list_filter = ('pricing_type', 'is_active')
    search_fields = ('vendor__shop_name',)