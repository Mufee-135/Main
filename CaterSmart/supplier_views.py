import profile
from urllib3 import request
from django.contrib.auth.models import User
from urllib3 import request
from django.shortcuts import render, redirect, get_object_or_404
from .models import Profile, StockRequest, Supplier, Inventory, Notification, Report
from django.contrib.auth.decorators import login_required
from .supplier_forms import InventoryForm

@login_required
def supplier_profile(request):
    supplier = get_object_or_404(Supplier, user=request.user)

    if request.method == "POST":
        supplier.company_name = request.POST.get('company_name')
        supplier.phone = request.POST.get('phone')
        supplier.address = request.POST.get('address')
        supplier.save()
        return redirect('supplier_profile')

    return render(request, 'supplier/profile.html', {'supplier': supplier})

@login_required
def receive_stock_requests(request):
    supplier = Supplier.objects.get(user=request.user)

    requests = StockRequest.objects.filter(supplier=supplier)

    return render(request, 'supplier/stock_requests.html', {
        'requests': requests
    })
@login_required
def update_supply_status(request, request_id):
    stock_request = StockRequest.objects.get(id=request_id)

    if request.method == "POST":
        new_status = request.POST.get('status')
        stock_request.status = new_status
        stock_request.save()

        # 🔥 AUTO ADD TO INVENTORY WHEN DELIVERED
        if new_status == "Delivered":

            inventory_item, created = Inventory.objects.get_or_create(
                item_name=stock_request.item_name,
                supplier=stock_request.supplier,
                defaults={
                    'quantity_available': stock_request.quantity,
                    'reorder_level': 100  # default value
                }
            )

            # If item already exists → increase quantity
            if not created:
                inventory_item.quantity_available += stock_request.quantity
                inventory_item.save()

        return redirect('receive_stock_requests')

    return render(request, 'supplier/update_stock.html', {
        'stock_request': stock_request
    })
@login_required
def inventory_monitoring(request):
    supplier = get_object_or_404(Supplier, user=request.user)
    items = Inventory.objects.filter(supplier=supplier)

    return render(request, 'supplier/inventory.html', {'items': items})

@login_required
def event_requirements(request):
    from .models import Event, Menu
    from datetime import date

    today = date.today()
    events = Event.objects.filter(booking__order__isnull=False, event_date__gte=today).distinct()
    for event in events:
        booking = event.booking_set.first()
        if booking and booking.order:
            event.required_items = booking.order.menu_items.all()
        else:
            event.required_items = []

    menus = Menu.objects.all()

    return render(request, 'supplier/event_requirements.html', {
        'events': events,
        'menus': menus
    })

@login_required
def communication(request):

    if request.method == "POST":
        message = request.POST.get("message")

        # Get admin profile - try role='admin' first, then superuser
        admin_profile = Profile.objects.filter(role='admin').first()
        if not admin_profile:
            admin_user = User.objects.filter(is_superuser=True).first()
            if admin_user:
                admin_profile = admin_user.profile

        if admin_profile and message:
            Notification.objects.create(
                recipient=admin_profile,
                sender=request.user.profile,
                title="Message from Supplier",
                message=message,
                sender_role='supplier'
            )

    return render(request, "supplier/communication.html")
@login_required
def supplier_reports(request):
    reports = Report.objects.all()
    return render(request, 'supplier/reports.html', {
        'reports': reports
    })

@login_required
def supplier_notifications(request):
    profile = request.user.profile

    notifications = Notification.objects.filter(
        recipient=profile
    ).order_by('-created_at')
    return render(request, 'supplier/notifications.html', {
        'notifications': notifications
    })


@login_required
def add_inventory(request):

    supplier = Supplier.objects.get(user=request.user)

    if request.method == 'POST':
        form = InventoryForm(request.POST)
        if form.is_valid():
            inventory = form.save(commit=False)
            inventory.supplier = supplier
            inventory.save()
            return redirect('supplier_dashboard')
    else:
        form = InventoryForm()

    return render(request, 'supplier/add_inventory.html', {'form': form})
@login_required
def view_stock_requests(request):

    supplier = Supplier.objects.get(user=request.user)

    requests = StockRequest.objects.filter(
        inventory_item__supplier=supplier,
        status='pending'
    )

    return render(request, 'supplier/view_requests.html', {'requests': requests})

@login_required
def update_stock_request(request, request_id, action):

    stock_request = StockRequest.objects.get(id=request_id)

    if action == 'approve':
        if stock_request.inventory_item.quantity_available >= stock_request.requested_quantity:

            stock_request.inventory_item.quantity_available -= stock_request.requested_quantity
            stock_request.inventory_item.save()

            stock_request.status = 'approved'
        else:
            stock_request.status = 'rejected'

    elif action == 'reject':
        stock_request.status = 'rejected'

    stock_request.save()

    return redirect('view_stock_requests')
@login_required
def update_stock(request, item_id):

    supplier = Supplier.objects.get(user=request.user)
    item = Inventory.objects.get(id=item_id, supplier=supplier)

    if request.method == "POST":
        quantity = request.POST.get("quantity")

        if quantity:
            item.quantity_available = quantity
            item.save()

        return redirect("supplier_dashboard")

    return render(request, "supplier/update_stock.html", {"item": item})