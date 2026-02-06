from .models import Notification

def send_notification(order, channel, recipient, message, event_key):
    # Idempotency guard
    if Notification.objects.filter(order=order, event_key=event_key).exists():
        return

    notif = Notification.objects.create(
        order=order,
        channel=channel,
        recipient=recipient,
        message=message,
        event_key=event_key
    )

    try:
        # 🔌 PROVIDER (for now: console)
        print(f"[NOTIFY:{channel}] To {recipient} → {message}")

        # Later: plug Twilio / WhatsApp here
        notif.status = Notification.Status.SENT
    except Exception:
        notif.status = Notification.Status.FAILED

    notif.save()
