from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL


class Vendor(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='vendor_profile'
    )

    shop_name = models.CharField(max_length=255)
    address = models.TextField()
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    is_approved = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.shop_name


class Service(models.Model):
    """
    Master service table
    Example: Wash, Wash + Iron, Dry Clean
    """
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class VendorService(models.Model):
    """
    Pricing & service configuration per vendor
    """
    PRICING_TYPE_CHOICES = (
        ('PER_KG', 'Per Kg'),
        ('PER_ITEM', 'Per Item'),
    )

    vendor = models.ForeignKey(
        'Vendor',
        on_delete=models.CASCADE,
        related_name='services'
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE
    )

    pricing_type = models.CharField(
        max_length=20,
        choices=PRICING_TYPE_CHOICES
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('vendor', 'service')

    def __str__(self):
        return f"{self.vendor.shop_name} - {self.service.name}"