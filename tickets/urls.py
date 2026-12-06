from django.urls import path
from . import views
from django.contrib.auth import views as auth

urlpatterns = [
    path('login/', auth.LoginView.as_view(), name='login'),
    path('logout/', auth.LogoutView.as_view(), name='logout'),
    path('', views.ticket_list, name='ticket_list'),
    path('ticket/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('ticket/create/', views.ticket_create, name='ticket_create'),
    path('ticket/<int:pk>/update/', views.ticket_update, name='ticket_update'),
    path('ticket/<int:pk>/delete/', views.ticket_delete, name='ticket_delete'),
    path('ticket/<int:pk>/assign/', views.ticket_assign, name='ticket_assign'),
    path('ticket/<int:pk>/status/', views.ticket_status_update, name='ticket_status_update'),
]