from django.urls import path
from . import views

urlpatterns = [
    # Home (root) and Authentication
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Home + Dashboard
    path('home/', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),


    path('Admin1/admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),

path('Admin1/manage_users/', views.manage_users, name='manage_users'),
path('Admin1/manage_users/create/', views.create_user, name='create_user'),
path('Admin1/manage_users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
path('Admin1/manage_users/<int:user_id>/delete/', views.delete_user, name='delete_user'),

# ---------------------------
# MENU MANAGEMENT
# ---------------------------
path('Admin1/manage_menu/', views.manage_menu, name='manage_menu'),
path('Admin1/manage_menu/create/', views.create_menu, name='create_menu'),
path('Admin1/manage_menu/<int:pk>/edit/', views.edit_menu, name='edit_menu'),
path('Admin1/manage_menu/<int:pk>/delete/', views.delete_menu, name='delete_menu'),

# ---------------------------
# EVENT MANAGEMENT
# ---------------------------
path('Admin1/manage_events/', views.manage_events, name='manage_events'),
path('Admin1/manage_events/create/', views.create_event, name='create_event'),
path('Admin1/manage_events/<int:pk>/edit/', views.edit_event, name='edit_event'),
path('Admin1/manage_events/<int:pk>/delete/', views.delete_event, name='delete_event'),

# ---------------------------
# ORDER MANAGEMENT
# ---------------------------
path('Admin1/manage_orders/', views.manage_orders, name='manage_orders'),
path('Admin1/manage_orders/<int:pk>/edit/', views.edit_order, name='edit_order'),
path('Admin1/manage_orders/<int:pk>/delete/', views.delete_order, name='delete_order'),

# ---------------------------
# BILLING & PAYMENTS
# ---------------------------
path('Admin1/billing_payment/', views.admin_payment_history, name='admin_payment_history'),
    path(
        'Admin1/billing_payment/complete/<int:payment_id>/',
        views.admin_mark_payment_completed,
        name='admin_mark_payment_completed'
    ),
    path(
        'Admin1/billing_payment/receipt/<int:payment_id>/',
        views.admin_generate_receipt,
        name='admin_generate_receipt'
    ),
# fixed: before it was billing_payments (wrong)

# ---------------------------
# REPORT GENERATION
# ---------------------------
path('Admin1/report_generation/', views.report_generation, name='report_generation'),
path('Admin1/report_generation/create/', views.create_report, name='create_report'),

# ---------------------------
# SUPPLIER MANAGEMENT
# ---------------------------
path('supplier/supplier_dashboard/',views.supplier_dashboard,name="supplier_dashboard"),
path('Admin1/supplier_management/', views.supplier_management, name='supplier_management'),
path('Admin1/supplier_management/create/', views.create_supplier, name='create_supplier'),
path('Admin1/supplier_management/<int:pk>/edit/', views.edit_supplier, name='edit_supplier'),
path('Admin1/supplier_management/<int:pk>/delete/', views.delete_supplier, name='delete_supplier'),

# ---------------------------
# STAFF MANAGEMENT
# ---------------------------
path('Admin1/staff_management/', views.staff_management, name='staff_management'),
path('Admin1/staff_management/assign_staff/', views.assign_staff, name='assign_staff'),
path('Admin1/staff_management/assign_staff/<int:user_id>/', views.assign_staff_details, name='assign_staff_details'),
path('Admin1/staff_management/<int:pk>/edit/', views.edit_staff, name='edit_staff'),
path('Admin1/staff_management/<int:pk>/delete/', views.delete_staff, name='delete_staff'),

# ---------------------------
# NOTIFICATIONS
# ---------------------------
path('Admin1/notifications/', views.notifications, name='notifications'),
path('Admin1/notifications/create/', views.create_notification, name='create_notification'),
path('Admin1/notifications/admin_notifications/', views.admin_notifications, name='admin_notifications'),
path('Admin1/notifications/admin_notifications/reply/<int:pk>/', views.reply_notification, name='reply_notification'),
#---------------------------
#---------Booking------
#--------------------------
path("Admin1/bookings/", views.manage_bookings, name="manage_bookings"),
path("Admin1/bookings/update/<int:booking_id>/", views.update_booking_status, name="update_booking_status"),


path("Admin1/packages/",views.manage_packages, name="manage_packages"),
path('Admin1/packagees/add_package/', views.add_package, name='add_package'),
path('Admin1/packages/<int:pk>/edit/', views.edit_package, name='edit_package'),
path('Admin1/packages/<int:pk>/delete/', views.delete_package, name='delete_package'),

# Feedbacks
path('Admin1/feedbacks/', views.manage_feedbacks, name='manage_feedbacks'),


    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/customer_dashboard/', views.customer_dashboard, name='customer_dashboard'),

    # Event / Booking
    path('customers/book_event/', views.book_event, name='book_event'),
    path('customers/customize-menu/<int:booking_id>/',views.customize_menu,name='customize_menu'),
    path('customers/my-bookings/',views.my_bookings,name='my_bookings'),
    path('order_summary/<int:order_id>/',views.order_summary,name='order_summary'),
    path('customers/order-tracking/<int:order_id>/',views.order_tracking,name='order_tracking'),
    path('customers/payment/<int:order_id>/',views.make_payment,name='make_payment'),
    path('customers/payment_receipt/<int:order_id>/',views.payment_receipt,name='payment_receipt'),
    path(
    'customers/feedback/<int:booking_id>/',views.give_feedback,name='give_feedback'),

    # path('customers/feedback/<int:booking_id>/',views.submit_feedback,name='submit_feedback'),
    path('customers/notifications/',views.customer_notifications,name='customer_notifications'),


   
    # path('customers/order-summary/<int:order_id>/', views.order_summary, name='order_summary'),

    # Packages
    path('customers/browse_packages/', views.browse_packages, name='browse_packages'),

    # # Orders & Tracking
    path('customers/order_tracking/', views.order_tracking, name='order_tracking'),

    # # Payments
    # path('customers/payment/', views.payment, name='payment'),

    # # Feedback
    # path('customers/feedback/', views.give_feedback, name='feedback'),

    # # Notifications
    # path('notifications/', views.notifications, name='notifications'),

    # path('customers/create/', views.customer_create, name='customer_create'),
    # path('customers/update/<int:id>/', views.customer_update, name='customer_update'),
    # path('customers/delete/<int:id>/', views.customer_delete, name='customer_delete'),
   
    # Menu
#     path('menus/', views.menu_list, name='menu_list'),

#     # Events
#     path('events/', views.event_list, name='event_list'),

#     # Staff
path("staff/staff_dashboard/", views.staff_dashboard, name="staff_dashboard"),
path("staff/update-order/<int:order_id>/", views.update_order_status, name="update_order_status"),
path('staff/assigned-events/', views.assigned_events, name='assigned_events'),

path('Admin1/send_stock_request/', views.send_stock_request, name='send_stock_request'),
#     path('staff/', views.staff_list, name='staff_list'),

#     # Orders
#     path('orders/', views.order_list, name='order_list'),

#     # Payments
#     path('payments/', views.payment_list, name='payment_list'),
]
