
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404 
from django.contrib.auth.decorators import login_required
from .models import Ticket , AuditLog
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from .forms import TicketForm, TicketAssignForm, TicketStatusForm
from django.db import transaction
# Create your views here.
@login_required
def ticket_list(request):
    #this view retrieves all tickets that belong to the user or are assigned to the user from the database and renders them in the ticket_list.html template. It also allows users to search for tickets by title or description using a query parameter 'q'.
    query = request.GET.get('q')
    user = request.user
    
    if  user.groups.filter(name='analyst').exists():
        tickets =  Ticket.objects.filter(Q(assigned_to=user) | Q(owner=user))
        if query:
            tickets = tickets.filter(Q(title__icontains=query) | Q(desc__icontains=query))
    elif user.groups.filter(name='employee').exists():
        tickets = Ticket.objects.filter(owner=user)
        if query:
            tickets = tickets.filter(Q(title__icontains=query) | Q(desc__icontains=query))
    elif  user.is_superuser or user.groups.filter(name='sec admin').exists():
        tickets = Ticket.objects.all()
    else:
        raise PermissionDenied("You do not have permission to view this page.")
    return render(request, 'ticket/ticket_list.html', {'tickets': tickets})
@login_required
def ticket_detail(request, pk):
    user = request.user
    if user.is_superuser or user.groups.filter(name='sec admin').exists():
        ticket = get_object_or_404(Ticket, pk=pk)
    else:
        # This view retrieves a specific ticket the user can access.
        ticket = Ticket.objects.filter(Q(owner=user) | Q(assigned_to=user))
        ticket = get_object_or_404(ticket, pk=pk)
    return render(request, 'ticket/ticket_detail.html', {'ticket': ticket})
@login_required
def ticket_create(request):
    #this view allows users to create a new ticket. It uses the TicketForm to validate the input data and save the new ticket to the database. The owner of the ticket is set to the currently logged-in user.
   if not request.user.groups.filter(name__in=['employee', 'analyst','sec admin']).exists():
        raise PermissionDenied("You do not have permission to create a ticket.")
   else:
        if request.method == 'POST':
         form = TicketForm(request.POST)
         if form.is_valid():
                ticket = form.save(commit=False)
                ticket.owner = request.user
                ticket.status = 'Open'  # Set the status to 'Open' by default when creating a new ticket
                ticket.assigned_to = None  # Set the assigned_to field to None by default when creating a new ticket
                with transaction.atomic():
                    ticket.save()
                    AuditLog.objects.create(ticket_id=ticket.id, action='CREATE', performed_by=request.user, new_value=f'Title: {ticket.title}, Priority: {ticket.priority}, Status: {ticket.status}, Category: {ticket.category}')
                return redirect('ticket_list')
           
        else:
         form = TicketForm()
        return render(request, 'ticket/ticket_form.html', {'form': form})

@login_required
def ticket_update(request, pk):
    #this view allows users to update an existing ticket. It checks if the user has permission to update the ticket (either the owner or an analyst). It uses the TicketForm to validate the input data and save the updated ticket to the database.
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user
    is_owner = user == ticket.owner
    is_analyst = user == ticket.assigned_to and user.groups.filter(name='analyst').exists()
    is_superuser = user.is_superuser
    is_sec_admin = user.groups.filter(name='sec admin').exists()
    if not (is_owner or is_analyst or is_superuser or is_sec_admin):
        raise PermissionDenied("You do not have permission to edit this ticket.")
    if request.method == 'POST':
        form = TicketForm(request.POST, instance=ticket)
        old_priority = ticket.priority
        old_category = ticket.category
        if form.is_valid():
          if form.has_changed():
            with transaction.atomic():
             form.save()
             AuditLog.objects.create(ticket_id=ticket.id, action='STATUS_CHANGE', performed_by=request.user, old_value=f'Priority: {old_priority}, Category: {old_category}', new_value=f'Priority: {ticket.priority}, Category: {ticket.category}')
             return redirect('ticket_detail', pk=ticket.pk)
    else:
        form = TicketForm(instance=ticket)
    return render(request, 'ticket/ticket_form.html', {'form': form})
@login_required
def ticket_delete(request, pk):
    #this view allows users to delete an existing ticket. It checks if the user has permission to delete the ticket (either the owner or a superuser). If the user has permission, the ticket is deleted from the database.
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user
    is_superuser = user.is_superuser
    is_sec_admin = user.groups.filter(name='sec admin').exists()
    if not ( is_superuser or is_sec_admin):
        raise PermissionDenied("You do not have permission to delete this ticket.")
    if request.method == 'POST':
        delete_ticket_id = ticket.pk
        old_title = ticket.title
        old_priority = ticket.priority
        old_status = ticket.status
        old_category = ticket.category
        with transaction.atomic():
            ticket.id = delete_ticket_id
            new_value = 'deleted'
            ticket.delete()
            AuditLog.objects.create(ticket_id=ticket.id, action='DELETE', performed_by=request.user, old_value=f'Title: {old_title}, Priority: {old_priority}, Status: {old_status}, Category: {old_category}')
        return redirect('ticket_list')
    return render(request, 'ticket/ticket_confirm_delete.html', {'ticket': ticket})

@login_required
def ticket_assign(request, pk):
    #this view allows superusers to assign a ticket to an analyst. It checks if the user is a superuser . If the user is a superuser, it retrieves the ticket and displays a form (TicketAssignForm) to assign the ticket to an analyst. If the form is submitted and valid, the ticket is updated with the assigned analyst and the user is redirected to the ticket detail page.
    user = request.user
    is_sec_admin = user.groups.filter(name='sec admin').exists()
    if not (user.is_superuser or is_sec_admin):
        raise PermissionDenied("You do not have permission to assign this ticket.")
    ticket = get_object_or_404(Ticket, pk=pk)
    form = TicketAssignForm(request.POST or None, instance=ticket)
    if request.method == 'POST':
      if form.is_valid():
        if form.has_changed():
         old_analyst = ticket.assigned_to.username if ticket.assigned_to else 'Unassigned'
         with transaction.atomic():
            ticket = form.save()
            AuditLog.objects.create(ticket_id=ticket.id, action='ASSIGN', performed_by=request.user, old_value=f'Assigned to: {old_analyst}', new_value=f'Assigned to: {ticket.assigned_to.username if ticket.assigned_to else "Unassigned"}')
        return redirect('ticket_detail', pk=ticket.pk)
    return render(request, 'ticket/ticket_assign_form.html', {'form': form, 'ticket': ticket})
@login_required
def ticket_status_update(request, pk):
    #this view allows analysts to update the status of a ticket. It checks if the user is an analyst and if they are assigned to the ticket. If the user has permission, it retrieves the ticket and displays a form (TicketStatusForm) to update the status of the ticket. If the form is submitted and valid, the ticket's status is updated and the user is redirected to the ticket detail page.
    user = request.user
    ticket = get_object_or_404(Ticket, pk=pk)
    is_sec_admin = user.groups.filter(name='sec admin').exists()
    if not ((user.groups.filter(name='analyst').exists() and user == ticket.assigned_to) or user.is_superuser or is_sec_admin):
        raise PermissionDenied("You do not have permission to update the status of this ticket.")
    form = TicketStatusForm(request.POST or None, instance=ticket)
    if request.method == 'POST':
        if form.is_valid():
            if form.has_changed():
                old_status = ticket.status
                with transaction.atomic():
                 ticket = form.save()
                 AuditLog.objects.create(ticket_id=ticket.id, action='UPDATE', performed_by=request.user, old_value=f'Status: {old_status}', new_value=f'Status: {ticket.status}')
            return redirect('ticket_detail', pk=ticket.pk)
    return render(request, 'ticket/ticket_status_form.html', {'form': form, 'ticket': ticket})