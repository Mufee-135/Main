from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Staff, Order, Notification
from .staff_forms import StaffProfileForm, OrderStatusForm
from django.contrib.auth.models import User


# 1️⃣ Manage Profile + Shift Planning
@login_required
def manage_profile(request):
    staff = get_object_or_404(Staff, user=request.user)

    if request.method == "POST":
        form = StaffProfileForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            return redirect('staff_dashboard')
    else:
        form = StaffProfileForm(instance=staff)

    return render(request, "staff/staff_profile.html", {
        "form": form,
        "staff": staff,
    })


# 2️⃣ View Assigned Events
@login_required
def assigned_events(request):
    staff = get_object_or_404(Staff, user=request.user)
    event = staff.assigned_event

    orders = Order.objects.filter(
        booking__event=event
    ) if event else None

    return render(request, "staff/assigned_events.html", {
        "event": event,
        "assigned_event": event,
       
    })


# 3️⃣ Update Order Status
@login_required
def staff_orders(request):
    staff = Staff.objects.get(user=request.user)
    assigned_event = staff.assigned_event

    orders = []

    if assigned_event:
        orders = Order.objects.filter(booking__event=assigned_event)

    context = {
        "orders": orders
    }

    return render(request, "staff/staff_orders.html", context)

@login_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        order.order_status = new_status
        order.save()

    return redirect("staff_orders")


# 4️⃣ Notifications
@login_required
def staff_notifications(request):

    notifications = Notification.objects.filter(
        recipient=request.user.profile
    ).order_by('-created_at')

    return render(request, "staff/staff_notifications.html", {
        "notifications": notifications
    })
from .staff_forms import SendNotificationForm

@login_required
def send_notification(request):

    if request.method == "POST":
        form = SendNotificationForm(request.POST)

        if form.is_valid():
            notification = form.save(commit=False)
            notification.sender = request.user.profile
            notification.sender_role = "staff"
            notification.save()

            return redirect("staff_dashboard")

    else:
        form = SendNotificationForm()

    return render(request, "staff/send_notifications.html", {
        "form": form
    })