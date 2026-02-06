from django.db import models
from orders.models import Order

class Notification(models.Model):
    class Channel(models.TextChoices):
        SMS = 'SMS', 'SMS'
        WHATSAPP = 'WHATSAPP', 'WhatsApp'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SENT = 'SENT', 'Sent'
        FAILED = 'FAILED', 'Failed'

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    channel = models.CharField(max_length=20, choices=Channel.choices)
    recipient = models.CharField(max_length=20)  # mobile
    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    event_key = models.CharField(
        max_length=50,
        help_text="Used to avoid duplicate notifications"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('order', 'event_key')

    def __str__(self):
        return f"{self.channel} → {self.recipient} ({self.status})"
