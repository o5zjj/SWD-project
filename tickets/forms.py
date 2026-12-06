from .models import Ticket
from django import forms
from django.contrib.auth.models import User
class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['title', 'desc', 'priority', 'category']

class TicketAssignForm(forms.ModelForm):
    assigned_to = forms.ModelChoiceField(queryset=User.objects.filter(groups__name='analyst', is_active=True), required=False, empty_label="Unassigned")
    class Meta:
        model = Ticket
        fields = ['assigned_to']
        
class TicketStatusForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['status']

