from django.urls import path
from . import supplier_views

urlpatterns = [

    path('supplier/profile/', supplier_views.supplier_profile, name='supplier_profile'),
    path('supplier/stock/', supplier_views.receive_stock_requests, name='receive_stock_requests'),
    path('supplier/update-status/<int:request_id>/', supplier_views.update_supply_status, name='update_status'),
    path('supplier/inventory/', supplier_views.inventory_monitoring, name='inventory_monitoring'),
    path('supplier/events/', supplier_views.event_requirements, name='event_requirements'),
    path('supplier/communication/',supplier_views.communication, name='communication'),
    path('supplier/reports/', supplier_views.supplier_reports, name='supplier_reports'),
    path('supplier/report_generation/', supplier_views.supplier_report_generation, name='supplier_report_generation'),
    path('supplier/notifications/', supplier_views.supplier_notifications, name='supplier_notifications'),
    path('supplier/add-inventory/', supplier_views.add_inventory, name='add_inventory'),
    path('supplier/stock_requests/', supplier_views.view_stock_requests, name='view_stock_requests'),
    path('supplier/update_request/<int:request_id>/<str:action>/', supplier_views.update_stock_request, name='update_stock_request'),
    path('supplier/update-stock/<int:item_id>/', supplier_views.update_stock, name='update_stock'),
]