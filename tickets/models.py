from django.db import models

# Create your models here.
#it represents the ticket model which will be used to create tickets in the database. It has fields for title, owner, description, priority, status, created and updated timestamps. The owner field is a foreign key to the built-in User model provided by Django's authentication system. The priority and status fields have choices defined for them to restrict the values that can be stored in those fields. 
class Ticket(models.Model):
    title = models.CharField(max_length=100)
    owner = models.ForeignKey('auth.User', on_delete=models.PROTECT)
    desc = models.TextField()
    priority = models.CharField(max_length=15, choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High'),('Critical', 'Critical')], default='Low')
    status = models.CharField(max_length=15, choices=[('Open', 'Open'), ('In Progress', 'In Progress'), ('Closed', 'Closed')], default='Open')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    #i made it as a choice field to apply allowlist validation 
    category = models.CharField(max_length=30, choices=[('Phishing', 'Phishing'), ('Malware', 'Malware'), ('Unauthorized Access', 'Unauthorized Access'), ('Data Breach', 'Data Breach'),('Denial of Service', 'Denial of Service'),('Suspicious Activity', 'Suspicious Activity'), ('Other', 'Other')], default='Other')
   #this field represents the user to whom the ticket is assigned it is a foreign key to the built-in User model provided by Django's authentication system the related_name attribute allows you to access the tickets assigned to a user using user.assigned_tickets. The null=True and blank=True options allow this field to be optional, meaning a ticket can exist without being assigned to a user and if the user whom assigned to the ticket is deleted, the ticket will not be deleted but the assigned_to field will be set to null.
    assigned_to = models.ForeignKey('auth.User', on_delete=models.SET_NULL, related_name='assigned_tickets', null=True, blank=True,limit_choices_to={'groups__name': 'analyst', 'is_active': True})
    def __str__(self):
        return self.title

class AuditLog(models.Model):
    ticket_id = models.PositiveIntegerField(null=True, blank=True)
    action = models.CharField(max_length=100)
    performed_by = models.ForeignKey('auth.User', on_delete=models.PROTECT, null=True)
    old_value = models.TextField(blank=True)
    new_value = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} on {self.ticket_id} by {self.performed_by.username if self.performed_by else 'Unknown'} at {self.timestamp}"