from django.db import models
from django.conf import settings
from vendors.models import Vendor, VendorService

User = settings.AUTH_USER_MODEL


class Order(models.Model):
    class Status(models.TextChoices):
        CREATED = 'CREATED', 'Created'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        PICKED_UP = 'PICKED_UP', 'Picked Up'
        WASHING = 'WASHING', 'Washing'
        READY = 'READY', 'Ready'
        OUT_FOR_DELIVERY = 'OUT_FOR_DELIVERY', 'Out for Delivery'
        DELIVERED = 'DELIVERED', 'Delivered'
        CANCELLED = 'CANCELLED', 'Cancelled'

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    vendor_service = models.ForeignKey(
        VendorService,
        on_delete=models.PROTECT
    )

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.CREATED
    )

    estimated_quantity = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Estimated kg or item count"
    )

    estimated_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    final_quantity = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True
    )

    final_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    pickup_address = models.TextField()
    pickup_slot = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} - {self.status}"


class OrderStatusLog(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='status_logs'
    )

    status = models.CharField(max_length=30)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Order {self.order.id} → {self.status}"
