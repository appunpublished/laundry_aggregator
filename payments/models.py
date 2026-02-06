from django.db import models
from orders.models import Order
from vendors.models import Vendor


class Payment(models.Model):
    class Status(models.TextChoices):
        INITIATED = 'INITIATED', 'Initiated'
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    class EscrowStatus(models.TextChoices):
        HOLD = 'HOLD', 'Hold'
        RELEASED = 'RELEASED', 'Released'
        PARTIAL_REFUND = 'PARTIAL_REFUND', 'Partial Refund'
        FULL_REFUND = 'FULL_REFUND', 'Full Refund'

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='payment'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.INITIATED
    )

    escrow_status = models.CharField(
        max_length=20,
        choices=EscrowStatus.choices,
        default=EscrowStatus.HOLD
    )

    gateway = models.CharField(
        max_length=50,
        default='RAZORPAY'
    )

    gateway_order_id = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    gateway_payment_id = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order {self.order.id} - {self.status}"




class VendorWallet(models.Model):
    vendor = models.OneToOneField(
        Vendor,
        on_delete=models.CASCADE,
        related_name='wallet'
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return f"{self.vendor.shop_name} Wallet"


class VendorWalletTransaction(models.Model):
    class Type(models.TextChoices):
        CREDIT = 'CREDIT', 'Credit'
        DEBIT = 'DEBIT', 'Debit'

    wallet = models.ForeignKey(
        VendorWallet,
        on_delete=models.CASCADE,
        related_name='transactions'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    txn_type = models.CharField(
        max_length=10,
        choices=Type.choices
    )

    reference = models.CharField(
        max_length=100
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.txn_type} ₹{self.amount}"