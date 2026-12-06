from django.contrib.auth.signals import user_logged_in, user_login_failed, user_logged_out
from django.dispatch import receiver
from .models import AuditLog
@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    # Log user login event
    
    AuditLog.objects.create(ticket_id=None, action='LOGIN', performed_by=user, new_value=f'User {user.username} logged in.')

@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
        # Log user login failure event
        username = credentials.get('username', 'Unknown')
        AuditLog.objects.create(ticket_id=None, action='LOGIN_FAILED', performed_by=None, new_value=f'User {username} failed to log in.')

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    # Log user logout event
    if user is None:
        return
    AuditLog.objects.create(ticket_id=None, action='LOGOUT', performed_by=user, new_value=f'User {user.username} logged out.')