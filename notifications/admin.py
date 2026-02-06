from django.contrib import admin
from .models import Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('order', 'channel', 'recipient', 'status', 'event_key', 'created_at')
    list_filter = ('channel', 'status')
    search_fields = ('recipient', 'event_key')
