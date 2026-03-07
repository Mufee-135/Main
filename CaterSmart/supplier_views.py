import profile
from urllib3 import request
from django.contrib.auth.models import User
from urllib3 import request
from django.shortcuts import render, redirect, get_object_or_404
from .models import Profile, StockRequest, Supplier, Inventory, Notification, Report
from django.contrib.auth.decorators import login_required
from .supplier_forms import InventoryForm
from .forms import ReportForm

# PDF generation imports
import io
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import matplotlib.pyplot as plt
from django.db.models import Count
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
    if request.method == "POST":
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.creator = request.user.profile
            report.save()
            return redirect('supplier_reports')
    else:
        form = ReportForm()
    
    reports = Report.objects.all()
    return render(request, 'supplier/reports.html', {
        'reports': reports,
        'form': form
    })

@login_required
def supplier_report_generation(request):
    supplier = get_object_or_404(Supplier, user=request.user)

    # ================= COLLECT SUPPLIER DATA =================

    inventory_items = Inventory.objects.filter(supplier=supplier).count()
    stock_requests = StockRequest.objects.filter(supplier=supplier).count()
    pending_requests = StockRequest.objects.filter(supplier=supplier, status='Pending').count()
    delivered_requests = StockRequest.objects.filter(supplier=supplier, status='Delivered').count()

    # ================= BAR CHART =================

    labels = ['Inventory Items', 'Total Requests', 'Pending Requests', 'Delivered Requests']
    values = [inventory_items, stock_requests, pending_requests, delivered_requests]

    chart1 = io.BytesIO()
    plt.figure(figsize=(8,5))
    plt.bar(labels, values, color=['blue', 'green', 'orange', 'red'])
    plt.title("Supplier Performance Overview")
    plt.ylabel("Count")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(chart1, format='png')
    plt.close()
    chart1.seek(0)

    # ================= PIE CHART - REQUEST STATUS =================

    status_data = StockRequest.objects.filter(supplier=supplier).values('status').annotate(total=Count('status'))

    statuses = [s['status'] for s in status_data]
    status_counts = [s['total'] for s in status_data]

    chart2 = io.BytesIO()

    if statuses:
        plt.figure(figsize=(6,6))
        plt.pie(status_counts, labels=statuses, autopct='%1.1f%%')
        plt.title("Stock Request Status Distribution")

        plt.savefig(chart2, format='png')
        plt.close()
        chart2.seek(0)

    # ================= PDF =================

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    elements = []

    # ================= COVER =================

    elements.append(Paragraph(f"Supplier Report - {supplier.name}", styles['Heading1']))
    elements.append(Paragraph("Performance Analytics Report", styles['Title']))
    elements.append(Spacer(1,20))

    elements.append(Paragraph(
        f"This report provides an overview of supplier performance for {supplier.name} "
        "including inventory management, stock request handling, and operational metrics.",
        styles['BodyText']
    ))

    elements.append(Spacer(1,30))

    # ================= BAR CHART =================

    elements.append(Paragraph("Supplier Performance Overview", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(Image(chart1, width=450, height=280))

    elements.append(Spacer(1,25))

    # ================= PIE CHART =================

    if statuses:
        elements.append(Paragraph("Stock Request Status Distribution", styles['Heading2']))
        elements.append(Spacer(1,10))

        elements.append(Image(chart2, width=400, height=300))

        elements.append(Spacer(1,25))

    # ================= ANALYTICS TEXT =================

    elements.append(Paragraph("Performance Insights", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(Paragraph(
        f"Supplier {supplier.name} currently manages <b>{inventory_items}</b> inventory items "
        f"and has processed <b>{stock_requests}</b> stock requests. "
        f"There are <b>{pending_requests}</b> pending requests and <b>{delivered_requests}</b> delivered requests.",
        styles['BodyText']
    ))

    elements.append(Spacer(1,30))

    # ================= SUMMARY TABLE =================

    table_data = [
        ["Metric", "Count"],
        ["Inventory Items", inventory_items],
        ["Total Stock Requests", stock_requests],
        ["Pending Requests", pending_requests],
        ["Delivered Requests", delivered_requests]
    ]

    table = Table(table_data, colWidths=[250,120])

    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#1e3c72")),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('GRID',(0,0),(-1,-1),0.5,colors.grey),
        ('ALIGN',(1,1),(-1,-1),'CENTER'),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
        ('BACKGROUND',(0,1),(-1,-1),colors.whitesmoke),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.whitesmoke, colors.lightgrey])
    ]))

    elements.append(Paragraph("Supplier Statistics Summary", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(table)

    # ================= BUILD PDF =================

    doc.build(elements)

    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="supplier_report_{supplier.name}.pdf"'

    return response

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