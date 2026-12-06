from django.contrib import admin
from .models import Ticket , AuditLog

#this is the admin interface for the Ticket model. It allows the admin user to view and manage tickets in the database.
@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'priority', 'status', 'created','category')
    list_filter = ('priority', 'status', 'created','category')
    search_fields = ('title', 'desc')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'action', 'performed_by', 'timestamp', 'new_value')
    list_filter = ('action', 'performed_by', 'timestamp')
    search_fields = ('ticket_id', 'action', 'performed_by__username', 'new_value')