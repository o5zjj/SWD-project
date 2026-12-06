from tickets.models import AuditLog


class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 403:
            # Log the unauthorized request
            user = getattr(request, 'user', None)
            AuditLog.objects.create(
                ticket_id=None,
                action='ACCESS_DENIED',
                performed_by=user if user and user.is_authenticated else None,
                new_value=f'{request.method} {request.path} - 403 Forbidden'
            )
        return response
    