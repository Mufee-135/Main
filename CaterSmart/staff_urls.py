from django.urls import path
from . import staff_views

urlpatterns = [
    path('staff_profile/', staff_views.manage_profile, name='staff_profile'),
    path('events/', staff_views.assigned_events, name='assigned_events'),
    path('staff/orders/', staff_views.staff_orders, name='staff_orders'),
    path('update_order/<int:order_id>/', staff_views.update_order_status, name='update_order_status'),
    path('staff_notifications/', staff_views.staff_notifications, name='staff_notifications'),
    path('send_notifications/', staff_views.send_notification, name='send_notifications'),

]
