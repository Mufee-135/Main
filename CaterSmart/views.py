from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from xhtml2pdf import pisa
import uuid
import io
import matplotlib.pyplot as plt
from django.template.loader import get_template
from django.db.models import F
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors

from .models import Event, Booking, Staff, Supplier

from CaterSmart.forms import (
     EventForm, OrderForm, PackageForm,UserForm, ProfileForm, MenuForm,
       ReportForm, SupplierForm, StaffForm, NotificationForm,PaymentForm
)
from .models import Admin, Booking, Inventory, Notification, Package, Profile, Customer, Menu, Event, Order, Payment, Report, Staff,Supplier



def login_redirect(request):
    role = request.user.profile.role

    if role == "admin":
        return redirect('admin_dashboard')

    elif role == "staff":
        return redirect('staff_dashboard')

    elif role == "customer":
        return redirect('customer_dashboard')

    elif role == "supplier":
        return redirect('supplier_dashboard')
    

# REGISTER VIEW FOR ALL ROLES

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username").strip()
        email = request.POST.get("email").strip()
        password = request.POST.get("password").strip()
        role = request.POST.get("role").strip()
        phone = request.POST.get("phone").strip()
        address = request.POST.get("address","").strip()


        # --- Validation ---
        if not username or not email or not password or not role:
            messages.error(request, "All fields are required!")
            return redirect('register')

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Invalid email format!")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('register')

        # --- Create User ---
        user = User.objects.create_user(username=username, email=email, password=password)
        profile = Profile.objects.create(user=user, role=role, phone=phone, address=address)

        # Create role-specific model
        if role == 'staff':
            Staff.objects.create(user=user, role='Server')  # default role
        elif role == 'customer':
            Customer.objects.create(user=profile, address=address)
        elif role == 'supplier':
            Supplier.objects.create(
                user=user,
                name=username,
                contact_person=username,
                phone=phone,
                email=email,
                address=address
            )
        elif role == 'admin':
            Admin.objects.create(user=profile, admin_id=username, department='General')

        messages.success(request, "Registration successful! You can now log in.")
        return redirect('login')

    return render(request, 'register.html')


# LOGIN FOR ALL ROLES
# ------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # If username does NOT exist → redirect to register
        if not User.objects.filter(username=username).exists():
            messages.warning(request, "No account found. Please register.")
            return redirect("register")

        # Authenticate
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return login_redirect(request)
        else:
            messages.error(request, "Incorrect password!")
            return redirect("login")

    return render(request, "login.html")




# ------------------------
# LOGOUT
# ------------------------
def logout_view(request):
    logout(request)
    return redirect("login")
    


# -------------------------------------
# REGISTER VIEW
# -------------------------------------
def register_view(request):
    if request.method == "POST":
        uname = request.POST.get("username")
        email = request.POST.get("email")
        pwd = request.POST.get("password")
        role = request.POST.get("role")
        phone = request.POST.get("phone")
        address = request.POST.get("address")

        # Check if username already exists
        if User.objects.filter(username=uname).exists():
            messages.error(request, "Username already taken. Please choose another.")
            return redirect("register")

        # Optional: Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered. Please use a different email.")
            return redirect("register")

        # Create user
        user = User.objects.create_user(username=uname, email=email, password=pwd)

        # Create profile
        Profile.objects.create(
            user=user,
            role=role,
            phone=phone,
            address=address,
        )

        messages.success(request, "Registration successful")
        return redirect("login")

    return render(request, "register.html")
# -------------------------------------
# HOME PAGE VIEW
# -------------------------------------
def home(request):
    return render(request, "home.html")


# -------------------------------------
# DASHBOARD
# -------------------------------------
def dashboard(request):
    total_customers = Customer.objects.count()
    total_staff = Staff.objects.count()
    total_orders = Order.objects.count()
    total_events = Event.objects.count()

    context = {
        "total_customers": total_customers,
        "total_staff": total_staff,
        "total_orders": total_orders,
        "total_events": total_events,
    }
    return render(request, "dashboard.html", context)


@login_required
def staff_dashboard(request):
    staff = Staff.objects.get(user=request.user)
    assigned_event = staff.assigned_event

    total_orders = 0
    completed_orders = 0
    pending_orders = 0

    if assigned_event:
        orders = Order.objects.filter(booking__event=assigned_event)

        total_orders = orders.count()
        completed_orders = orders.filter(order_status="Completed").count()
        pending_orders = orders.exclude(order_status="Completed").count()

    context = {
        "staff": staff,
        "assigned_event": assigned_event,
        "total_orders": total_orders,
        "completed_orders": completed_orders,
        "pending_orders": pending_orders,
    }

    return render(request, "staff/staff_dashboard.html", context)

@login_required
def supplier_dashboard(request):
    
    supplier = Supplier.objects.get(user=request.user)

    # Get inventory items of this supplier
    inventory = supplier.inventory_set.all()

    # Calculate summary values
    total_items = inventory.count()

    low_stock = inventory.filter(
        quantity_available__lte=F('reorder_level'),
        quantity_available__gt=0
    ).count()

    out_of_stock = inventory.filter(quantity_available=0).count()

    profile = Profile.objects.get(user=request.user)

    # ✅ Get notifications using Profile
    notifications = Notification.objects.filter(
        recipient=profile
    ).order_by('-created_at')[:5]


    context = {
        "inventory": inventory,
        "notifications": notifications,
        "total_items": total_items,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
    }

    return render(request, "supplier/supplier_dashboard.html", context)


# ==========================================================
#                  CUSTOMER CRUD OPERATIONS
# ==========================================================

# LIST
def customer_list(request):
    customers = Customer.objects.all()
    return render(request, "customers/list.html", {"customers": customers})


# CREATE
def customer_create(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        name = request.POST.get("name")
        phone = request.POST.get("phone")

        if not username or not email or not password:
            messages.error(request, "All fields are required")
            return redirect("customer_create")

        # create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # create customer profile
        Customer.objects.create(
            user=user,
            name=name,
            phone=phone
        )

        messages.success(request, "Customer created successfully")
        return redirect("customer_list")

    return render(request, "customers/create.html")

        # # Create user
        # user = User.objects.create_user(username=username, password=password)

        # # Create profile
        # profile = Profile.objects.create(
        #     user=user,
        #     role="customer",
        #     phone=phone,
        #     address=address,
        # )

    #     # Create customer entry
    #     Customer.objects.create(user=profile, address=address)

    #     return redirect("customer_list")

    # return render(request, "customers/create.html")


# UPDATE
def customer_update(request, id):
    customer = get_object_or_404(Customer, id=id)

    if request.method == "POST":
        customer.user.user.username = request.POST["username"]
        customer.user.phone = request.POST["phone"]
        customer.address = request.POST["address"]

        customer.user.user.save()
        customer.user.save()
        customer.save()

        return redirect("customer_list")

    return render(request, "customers/update.html", {"customer": customer})


# DELETE
def customer_delete(request, id):
    customer = get_object_or_404(Customer, id=id)
    user = customer.user.user

    user.delete()  # deletes user + profile + customer
    return redirect("customer_list")

@login_required
def customer_dashboard(request):

    # Get the logged-in user's profile
    profile = Profile.objects.get(user=request.user)

    # Get bookings that belong to this profile
    bookings = Booking.objects.filter(customer=profile)

    context = {
        'user': request.user,      # pass the logged-in user
        'bookings': bookings,      # correct queryset
    }

    return render(request, 'customers/customer_dashboard.html', context)

# @login_required
# def customer_dashboard(request):
#     # user=request.user
#     profile = Profile.objects.get(user=request.user)
#     bookings=Booking.objects.filter(customer=User)

#     context = {
#         'user':User,
#         'bookings':bookings,
#     }
#     return render(request,'customers/customer_dashboard.html',context)



# ==========================================================
#                  MENUS
# ==========================================================
def menu_list(request):
    menus = Menu.objects.all()
    return render(request, "menus/list.html", {"menus": menus})


# ==========================================================
#                  EVENTS
# ==========================================================
def event_list(request):
    events = Event.objects.all()
    return render(request, "events/list.html", {"events": events})


# ==========================================================
#                  ORDERS
# ==========================================================
def order_list(request):
    orders = Order.objects.all()
    return render(request, "orders/list.html", {"orders": orders})

@login_required
def order_tracking(request):
    orders = Order.objects.filter(
        customer=request.user.profile
    ).select_related('booking')

    return render(request, 'customers/order_tracking.html', {
        'orders': orders
    })


# ==========================================================
#                  PAYMENTS
# ==========================================================
def payment_list(request):
    payments = Payment.objects.all()
    return render(request, "payments/list.html", {"payments": payments})


# ==========================================================
#                  STAFF
# ==========================================================
def staff_list(request):
    staff = Staff.objects.all()
    return render(request, "staff/list.html", {"staff": staff})

#   Customer Module Views
# ==========================================================
@login_required
def browse_packages(request):
    packages = Package.objects.all()
    return render(request, 'customers/browse_packages.html', {
        'packages': packages
    })

# ---------- Book Event ----------
@login_required
def book_event(request):
    # package = get_object_or_404(Package, id=package_id)

    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save()

            # create booking
            booking = Booking.objects.create(
                customer=request.user.profile,
                event=event,
                status="Pending"
            )

            action = request.POST.get("action")

            if action == "customize":
                return redirect("customize_menu", booking_id=booking.id)

            # messages.success(
            #     request,
            #     f"{event.event_type} event booked successfully!"
            # )
            return redirect("customer_dashboard")

    else:
        form = EventForm()

    return render(request, "customers/book_event.html", {
        "form": form,
        # "package": package
    })



# ---------- Customize Menu & Place Order ----------
@login_required
def customize_menu(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user.profile
    )

    # ✅ get or create order (prevents UNIQUE error)
    order, created = Order.objects.get_or_create(
        booking=booking,
        defaults={
            'customer': request.user.profile,
            'payment_status': 'Pending',
            'order_status': 'In Progress'
        }
    )

    if request.method == "POST":
        selected_items = request.POST.getlist('menu_items')

        if not selected_items:
            messages.error(request, "Please select at least one menu item.")
            return redirect('customize_menu', booking.id)

        order.menu_items.set(selected_items)   # ✅ only once
        order.calculate_total_amount()         # ✅ calculates total
        order.save()

        messages.success(request, "Menu customized successfully!")
        return redirect('order_summary', order.id)

    # ✅ show only available menu items
    menu_items = Menu.objects.filter(availability_status=True)

    return render(request, 'customers/customize_menu.html', {
        'booking': booking,
        'menu_items': menu_items,
        'order': order
    })


# ---------- Order Summary ----------
@login_required
def order_summary(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user.profile
    )
    return render(request, 'customers/order_summary.html', {
        'order': order
    })

@login_required
def make_payment(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user.profile
    )

    # Safety check
    if order.booking.status != "Completed":
        messages.error(request, "Payment allowed only after event completion.")
        return redirect('my_bookings')

    if request.method == "POST":
        from CaterSmart.forms import PaymentForm
        form = PaymentForm(request.POST)

        if form.is_valid():
            payment = form.save(commit=False)
            payment.user = request.user
            payment.order = order
            payment.amount = order.total_amount
            payment.status = 'Completed'   # 🔥 IMPORTANT
            payment.save()

            # Update order
            order.payment_status = 'Paid'
            order.save()

            messages.success(request, "Payment completed successfully!")

            # ✅ Redirect ONLY after payment exists
            return redirect('payment_receipt', order.id)
    else:
        from CaterSmart.forms import PaymentForm
        form = PaymentForm()

    return render(request, 'customers/payment.html', {
        'form': form,
        'order': order
    })


# @login_required
# def submit_feedback(request, booking_id):
#     booking = get_object_or_404(
#         Booking,
#         id=booking_id,
#         customer=request.user.profile,
#         status='Completed'
#     )

#     from CaterSmart.forms import FeedbackForm

#     if request.method == "POST":
#         form = FeedbackForm(request.POST)
#         if form.is_valid():
#             feedback = form.save(commit=False)
#             feedback.booking = booking
#             feedback.customer = request.user.profile
#             feedback.save()
#             return redirect('customer_dashboard')
#     else:
#         form = FeedbackForm()

#     return render(request, 'customers/feedback.html', {
#         'form': form,
#         'booking': booking
#     })


@login_required
def customer_notifications(request):
    notifications = Notification.objects.filter(
        recipient=request.user.profile
    ).order_by('-created_at')

    return render(request, 'customers/notifications.html', {
        'notifications': notifications
    })

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(customer=request.user.profile)

    return render(request, 'customers/my_bookings.html', {
        'bookings': bookings
    })

# ==========================================================
# CaterSmart/views.py

def assigned_events(request):
    # Fetch assigned events for the staff
    # ensure only staff can access
    if not getattr(request.user, 'profile', None) or request.user.profile.role != 'staff':
        return redirect('login')

    staff = Staff.objects.filter(user=request.user).first()
    events = Event.objects.filter(id=staff.assigned_event.id) if staff and staff.assigned_event else Event.objects.none()
    return render(request, 'staff/assigned_events.html', {'events': events})

def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        order.order_status = new_status
        order.save()

        return redirect("staff_dashboard")

    return redirect("staff_dashboard")


@login_required
def staff_profile(request):
    # staff edits their own profile (Staff model)
    if not getattr(request.user, 'profile', None) or request.user.profile.role != 'staff':
        return redirect('login')

    staff = get_object_or_404(Staff, user=request.user)
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('staff_dashboard')
    else:
        form = StaffForm(instance=staff)

    return render(request, 'staff/staff_profile.html', {'form': form, 'staff': staff})
def admin_dashboard(request):
    context = {
        "events": Event.objects.all(),
        "bookings": Order.objects.all(),
        "staffs": Staff.objects.all(),
        "suppliers": Supplier.objects.all(),
        "reports": Report.objects.all(),
    }
    return render(request, "Admin1/admin_dashboard.html", context)


# -------- 1. Manage Users ----------
def manage_users(request):
    customers = Customer.objects.all()
    suppliers = Supplier.objects.all()
    staff = Staff.objects.all()
    return render(request, "Admin1/manage_users.html", {
        "customers": customers,
        "suppliers": suppliers,
        "staff": staff
    })


# -------- 2. Manage Menu ----------
def manage_menu(request):
    items = Menu.objects.all()
    return render(request, "Admin1/manage_menu.html", {"items": items})


# -------- 3. Manage Events ----------
def manage_events(request):
    events = Event.objects.all()
    return render(request, "Admin1/manage_events.html", {"events": events})


# -------- 4. Manage Orders ----------
def manage_orders(request):
    orders = Order.objects.all()
    return render(request, "Admin1/manage_orders.html", {"orders": orders})


# -------- 5. Billing & Payment ----------
def billing_payment(request):
    payments = Payment.objects.all()
    return render(request, "Admin1/billing_payment.html", {"payments": payments})


# -------- 6. Report Generation ----------
def report_generation(request):
    reports = Report.objects.all()
    return render(request, "Admin1/report_generation.html", {"reports": reports})


# -------- 7. Supplier Management ----------
def supplier_management(request):
    suppliers = Supplier.objects.all()
    inventory = Inventory.objects.all()
    return render(request, "Admin1/supplier_management.html", {
        "suppliers": suppliers,
        "inventory": inventory
    })


# -------- 8. Staff Management ----------
def staff_management(request):
    staff = Staff.objects.all()
    return render(request, "Admin1/staff_management/staff_management.html", {"staff": staff})


# -------- 9. Notification System ----------
def notifications(request):
    events = Event.objects.all()
    return render(request, "Admin1/notifications/notifications.html", {"events": events})

def is_admin(user):
    # adjust depending on your Profile relation
    return user.is_authenticated and getattr(user, "profile", None) and user.profile.role == 'admin'
@login_required
@user_passes_test(is_admin)
def manage_users(request):
    users = User.objects.all()
    return render(request, "Admin1/manage_users/manage_users.html", {"users": users})

@login_required
@user_passes_test(is_admin)
def create_user(request):
    if request.method == "POST":
        user_form = UserForm(request.POST)
        profile_form = ProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            u = user_form.save(commit=False)
            pwd = user_form.cleaned_data.get("password")
            if pwd:
                u.set_password(pwd)
            u.save()
            prof = profile_form.save(commit=False)
            prof.user = u
            prof.save()

            # Create role-specific model
            role = prof.role
            if role == 'staff':
                Staff.objects.create(user=u, role='Server')
            elif role == 'customer':
                Customer.objects.create(user=prof, address=prof.address)
            elif role == 'supplier':
                Supplier.objects.create(
                    user=u,
                    name=u.username,
                    contact_person=u.username,
                    phone=prof.phone,
                    email=u.email,
                    address=prof.address
                )
            elif role == 'admin':
                Admin.objects.create(user=prof, admin_id=u.username, department='General')

            messages.success(request, "User created.")
            return redirect("manage_users")
    else:
        user_form = UserForm()
        profile_form = ProfileForm()

    return render(request, "Admin1/manage_users/create_user.html",
                  {"user_form": user_form, "profile_form": profile_form})

@login_required
@user_passes_test(is_admin)
def edit_user(request, user_id):
    u = get_object_or_404(User, id=user_id)
    prof = getattr(u, "profile", Profile(user=u))

    if request.method == "POST":
        user_form = UserForm(request.POST, instance=u)
        profile_form = ProfileForm(request.POST, instance=prof)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            pwd = user_form.cleaned_data.get("password")
            if pwd:
                user.set_password(pwd)
            user.save()
            profile_form.save()
            messages.success(request, "User updated.")
            return redirect("manage_users")
    else:
        user_form = UserForm(instance=u)
        profile_form = ProfileForm(instance=prof)

    return render(request, "Admin1/manage_users/edit_user.html",
                  {"user_form": user_form, "profile_form": profile_form})

@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    u = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        u.delete()
        messages.success(request, "User deleted.")
        return redirect("manage_users")

    return render(request, "Admin1/manage_users/delete_users.html", {"user": u})
# ----- Menu CRUD -----

@login_required
@user_passes_test(is_admin)

def manage_menu(request):
    menu_items = Menu.objects.all()   # VERY IMPORTANT
    return render(request, 'Admin1/manage_menu/manage_menu.html', {
        'menu_items': menu_items
    })


@login_required
@user_passes_test(is_admin)
def create_menu(request):
    form = MenuForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_menu")

    return render(request, "Admin1/manage_menu/create_menu.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def edit_menu(request, pk):
    menu = get_object_or_404(Menu, pk=pk)
    form = MenuForm(request.POST or None, instance=menu)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_menu")

    return render(request, "Admin1/manage_menu/edit_menu.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def delete_menu(request, pk):
    menu = get_object_or_404(Menu, pk=pk)
    if request.method == "POST":
        menu.delete()
        return redirect("manage_menu")

    return render(request, "Admin1/manage_menu/delete_menu.html", {"menu": menu})

# ----- Events CRUD -----
@login_required
@user_passes_test(is_admin)
def manage_events(request):
    events = Event.objects.all()
    return render(request, "Admin1/manage_events/manage_events.html", {"events": events})

@login_required
@user_passes_test(is_admin)
def create_event(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_events")

    return render(request, "Admin1/manage_events/create_event.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def edit_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    form = EventForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_events")

    return render(request, "Admin1/manage_events/edit_event.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def delete_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == "POST":
        event.delete()
        return redirect("manage_events")

    return render(request, "Admin1/manage_events/delete_event.html", {"event": event})

# ----- Orders CRUD -----
@login_required
@user_passes_test(is_admin)
def manage_orders(request):
    orders = Order.objects.all()
    return render(request, "Admin1/manage_orders/manage_orders.html", {"orders": orders})

@login_required
@user_passes_test(is_admin)
def edit_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    form = OrderForm(request.POST or None, instance=order)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_orders")

    return render(request, "Admin1/manage_orders/edit_order.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def delete_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        order.delete()
        return redirect("manage_orders")

    return render(request, "Admin1/manage_orders/delete_orders.html", {"order": order})


# ----- Payments (Billing) -----
def admin_payment_history(request):
    payments = Payment.objects.all().order_by('-payment_date')
    return render(
        request,
        'Admin1/billing_payment/payment_history.html',
        {'payments': payments}
    )


# Mark payment as completed
def admin_mark_payment_completed(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    if payment.status != 'Completed':
        payment.status = 'Completed'
        payment.receipt_number = f"RCT-{uuid.uuid4().hex[:8].upper()}"
        payment.save()

    return redirect('admin_payment_history')


# Generate PDF receipt
def admin_generate_receipt(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    template = get_template('Admin1/billing_payment/receipt.html')
    html = template.render({'payment': payment})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="receipt_{payment.receipt_number}.pdf"'
    )

    pisa.CreatePDF(html, dest=response)
    return response

# ----- Reports -----

@login_required
@user_passes_test(is_admin)
def create_report(request):
    if request.method == "POST":
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.creator = request.user.profile
            report.save()
            messages.success(request, "Report generated.")
            return redirect("report_generation")
    else:
        form = ReportForm()
    return render(request, "Admin1/report_generation/create_report.html", {"form": form})

# ----- Suppliers & Inventory -----
@login_required
@user_passes_test(is_admin)
def supplier_management(request):
    suppliers = Supplier.objects.all()
    return render(request, "Admin1/supplier_management/supplier_management.html", {"suppliers": suppliers})

@login_required
@user_passes_test(is_admin)
def create_supplier(request):
    form = SupplierForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("supplier_management")

    return render(request, "Admin1/supplier_management/create_supplier.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def edit_supplier(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    form = SupplierForm(request.POST or None, instance=supplier)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("supplier_management")

    return render(request, "Admin1/supplier_management/edit_supplier.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def delete_supplier(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == "POST":
        supplier.delete()
        return redirect("supplier_management")

    return render(request, "Admin1/supplier_management/delete_supplier.html", {"supplier": supplier})

# ----- Staff Management -----

@login_required
@user_passes_test(is_admin)
def manage_staff(request):
    staff = Staff.objects.all()   # <-- VERY IMPORTANT
    return render(request, "Admin1/staff_management/staff_management.html", {"staff": staff})


@login_required
@user_passes_test(is_admin)
def assign_staff(request):

    # fetch staff users
    staff_users = Profile.objects.filter(role='staff')  # your profile model  
    # NOTE: if role field is in User model, use User.objects.filter(role='staff')

    return render(request, "Admin1/staff_management/assign_staff.html", {
        "staff_users": staff_users
    })

@login_required
@user_passes_test(is_admin)
def assign_staff_details(request, user_id):
    user = User.objects.get(id=user_id)

    staff, created = Staff.objects.get_or_create(user=user)

    if request.method == "POST":
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            return redirect("staff_management")  # <-- Correct URL name
    else:
        form = StaffForm(instance=staff)

    return render(request, "Admin1/staff_management/assign_staff_form.html", {
        "form": form,
        "user": user,
        "staff": staff
    })


@login_required
@user_passes_test(is_admin)
def edit_staff(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    form = StaffForm(request.POST or None, instance=staff)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("staff_management")

    return render(request, "Admin1/staff_management/edit_staff.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def delete_staff(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    if request.method == "POST":
        staff.delete()
        return redirect("staff_management")

    return render(request, "Admin1/staff_management/delete_staff.html", {"staff": staff})


# ----- Notifications -----
@login_required
@user_passes_test(is_admin)
def notifications_admin(request):
    notes = Notification.objects.all()
    return render(request, "Admin1/notifications/notifications.html", {"notes": notes})

@login_required
@user_passes_test(is_admin)
def create_notification(request):
    form = NotificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("notifications")

    return render(request, "Admin1/notifications/create_notification.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def manage_bookings(request):
    bookings = Booking.objects.all().order_by('booking_date')
    return render(request, "Admin1/bookings/manage_bookings.html", {
        "bookings": bookings
    })

@login_required
@user_passes_test(is_admin)
def update_booking_status(request, booking_id):
    booking = Booking.objects.get(id=booking_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        booking.status = new_status
        booking.save()

        # Update event status automatically
        if new_status == "Approved":
            booking.event.status = "Booked"
            booking.event.save()
        elif new_status in ["Rejected", "Cancelled"]:
            booking.event.status = "Available"
            booking.event.save()
        elif new_status == "Completed":
            booking.event.status = "Completed"
            booking.event.save()

        return redirect("manage_bookings")

    return render(request, "Admin1/bookings/update_booking_status.html", {
        "booking": booking
    })
    
def manage_packages(request):
    packages = Package.objects.all().order_by('name')
    return render(request, 'Admin1/packages/manage_packages.html', {'packages': packages})


def add_package(request):
    if request.method == 'POST':
        form = PackageForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_packages')
    else:
        form = PackageForm()

    return render(request, 'Admin1/packages/add_package.html', {
        'form': form
    })


def edit_package(request, pk):
    package = get_object_or_404(Package, pk=pk)

    if request.method == 'POST':
        form = PackageForm(request.POST, instance=package)
        if form.is_valid():
            form.save()
            return redirect('manage_packages')
    else:
        form = PackageForm(instance=package)

    return render(request, 'Admin1/packages/edit_package.html', {
        'form': form
    })


def delete_package(request, pk):
    package = get_object_or_404(Package, pk=pk)

    if request.method == 'POST':
        package.delete()
        return redirect('manage_packages')

    return render(request, 'Admin1/packages/delete_package.html', {
        'package': package
    })

@login_required
def payment_receipt(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user.profile
    )

    payment = order.payments.filter(status='Completed').first()

    if not payment:
        messages.error(request, "Payment not found for this order.")
        return redirect('my_bookings')

    return render(request, 'customers/payment_receipt.html', {
        'order': order,
        'payment': payment
    })
@login_required
def give_feedback(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user.profile
    )

    # 🔒 Safety checks
    if booking.status != 'Completed':
        messages.error(request, "Event not completed yet.")
        return redirect('my_bookings')

    if booking.order.payment_status != 'Paid':
        messages.error(request, "Complete payment before feedback.")
        return redirect('my_bookings')

    if hasattr(booking, 'feedback'):
        messages.info(request, "Feedback already submitted.")
        return redirect('customer_dashboard')

    from CaterSmart.forms import FeedbackForm

    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.customer = request.user.profile
            feedback.booking = booking
            feedback.save()

            messages.success(request, "Thank you for your feedback ❤️")
            return redirect('customer_dashboard')
    else:
        form = FeedbackForm()

    return render(request, 'customers/feedback.html', {
        'form': form,
        'booking': booking
    })


# ---------Manage Feedbacks (Admin)----------
@login_required
@user_passes_test(is_admin)
def manage_feedbacks(request):
    from .models import Feedback
    feedbacks = Feedback.objects.all().select_related('customer', 'booking')
    return render(request, 'Admin1/feedbacks/manage_feedbacks.html', {'feedbacks': feedbacks})

@login_required
def admin_notifications(request):
    admin_profile = request.user.profile

    notifications = Notification.objects.filter(
        recipient=admin_profile
    ).exclude(
        sender_role__in=['admin', 'system']
    ).order_by('-created_at')

    return render(request, "Admin1/notifications/admin_notifications.html", {
        "notifications": notifications
    })

@login_required
def reply_notification(request, pk):
    notification = get_object_or_404(Notification, pk=pk)

    # ✅ Mark original notification as read immediately
    if not notification.read_status:
        notification.read_status = True
        notification.save()

    if request.method == "POST":
        reply_message = request.POST.get("reply")

        # Send reply back to original sender
        if notification.sender:
            Notification.objects.create(
                recipient=notification.sender,
                sender=request.user.profile,
                title=f"Re: {notification.title}",
                message=reply_message,
                sender_role="admin"
            )

        return redirect("admin_notifications")

    return render(request, "Admin1/notifications/reply_notification.html", {
        "notification": notification
    })
from .models import StockRequest
# from .forms import StockRequestForm

@login_required
def send_stock_request(request):
    suppliers = Supplier.objects.all()

    if request.method == "POST":
        item_name = request.POST.get('item_name')
        quantity = request.POST.get('quantity')
        supplier_id = request.POST.get('supplier')

        supplier = Supplier.objects.get(id=supplier_id)

        StockRequest.objects.create(
            item_name=item_name,
            quantity=quantity,
            supplier=supplier
        )

        return redirect('send_stock_request')

    return render(request, 'Admin1/send_stock_request.html', {
        'suppliers': suppliers
    })

from django.db.models import Count

def report_generation(request):

    # ================= COLLECT DATA =================

    events = Event.objects.count()
    bookings = Booking.objects.count()
    staff = Staff.objects.count()
    suppliers = Supplier.objects.count()
    customers=Customer.objects.count()
    orders=Order.objects.count()

    # ================= BAR CHART =================

    labels = ['Events', 'Bookings', 'Staff', 'Suppliers','Customers','Orders']
    values = [events, bookings, staff, suppliers,customers,orders]

    chart1 = io.BytesIO()

    plt.figure(figsize=(8,5))
    plt.bar(labels, values)
    plt.title("System Overview")
    plt.ylabel("Count")
    plt.tight_layout()

    plt.savefig(chart1, format='png')
    plt.close()
    chart1.seek(0)

    # ================= PIE CHART =================

    event_data = Event.objects.values('event_type').annotate(total=Count('event_type'))

    event_types = [e['event_type'] for e in event_data]
    event_counts = [e['total'] for e in event_data]

    chart2 = io.BytesIO()

    if event_types:

        plt.figure(figsize=(6,6))
        plt.pie(event_counts, labels=event_types, autopct='%1.1f%%')
        plt.title("Event Type Distribution")

        plt.savefig(chart2, format='png')
        plt.close()
        chart2.seek(0)

    # ================= LINE CHART =================

    months = []
    month_counts = []

    for m in range(1,13):
        months.append(m)
        month_counts.append(Booking.objects.filter(booking_date__month=m).count())

    chart3 = io.BytesIO()

    plt.figure(figsize=(8,5))
    plt.plot(months, month_counts, marker='o')
    plt.title("Monthly Booking Trend")
    plt.xlabel("Month")
    plt.ylabel("Bookings")

    plt.savefig(chart3, format='png')
    plt.close()
    chart3.seek(0)

    # ================= PDF =================

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    elements = []

    # ================= COVER =================

    elements.append(Paragraph("CaterSmart Management System", styles['Heading1']))
    elements.append(Paragraph("Business Analytics Report", styles['Title']))
    elements.append(Spacer(1,20))

    elements.append(Paragraph(
        "This report provides an overview of system performance including "
        "events conducted, booking activity, staff availability and supplier engagement.",
        styles['BodyText']
    ))

    elements.append(Spacer(1,30))

    # ================= BAR CHART =================

    elements.append(Paragraph("System Performance Overview", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(Image(chart1, width=450, height=280))

    elements.append(Spacer(1,25))

    # ================= PIE CHART =================

    if event_types:

        elements.append(Paragraph("Event Type Distribution", styles['Heading2']))
        elements.append(Spacer(1,10))

        elements.append(Image(chart2, width=400, height=300))

        elements.append(Spacer(1,25))

    # ================= LINE CHART =================

    elements.append(Paragraph("Monthly Booking Trend", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(Image(chart3, width=450, height=280))

    elements.append(Spacer(1,25))

    # ================= ANALYTICS TEXT =================

    elements.append(Paragraph("Analytics Insights", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(Paragraph(
        f"The CaterSmart system currently manages <b>{events}</b> events "
        f"and <b>{bookings}</b> bookings. The operational workforce includes "
        f"<b>{staff}</b> staff members , <b>{suppliers}</b> suppliers ,<b> {customers}</b> customers"
        f"supporting catering services.",
        styles['BodyText']
    ))

    elements.append(Spacer(1,30))

    # ================= SUMMARY TABLE =================

    table_data = [
        ["Category", "Count"],
        ["Total Events", events],
        ["Total Bookings", bookings],
        ["Total Staff", staff],
        ["Total Suppliers", suppliers],
        ["Total Customers",customers],
        ["Total Orders",orders]
    ]

    table = Table(table_data, colWidths=[250,120])

    table.setStyle(TableStyle([

        ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#1e3c72")),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),

        ('GRID',(0,0),(-1,-1),0.5,colors.grey),

        ('ALIGN',(1,1),(-1,-1),'CENTER'),

        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),

        ('BACKGROUND',(0,1),(-1,-1),colors.whitesmoke),

        ('ROWBACKGROUNDS',(0,1),(-1,-1),
        [colors.whitesmoke, colors.lightgrey])

    ]))

    elements.append(Paragraph("System Statistics Summary", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(table)

    # ================= BUILD PDF =================

    doc.build(elements)

    buffer.seek(0)

    return HttpResponse(buffer, content_type='application/pdf')


from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import uuid

# Temporary storage for tokens (demo purpose)
reset_tokens = {}

def forgot_password(request):

    reset_link = None

    if request.method == "POST":

        email = request.POST.get("email")

        try:
            user = User.objects.get(email=email)

            token = str(uuid.uuid4())
            reset_tokens[token] = user.id

            reset_link = f"http://127.0.0.1:8000/reset-password/{user.id}/{token}/"

            # Email will print in terminal
            send_mail(
                "CaterSmart Password Reset",
                f"Click the link to reset your password:\n{reset_link}",
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=True
            )

            messages.success(request,"Reset link generated (check terminal)")

        except User.DoesNotExist:
            messages.error(request,"Email not found")

    return render(request,"forgot_password.html",{"reset_link":reset_link})


def reset_password(request,uid,token):

    if token not in reset_tokens:
        messages.error(request,"Invalid or expired link")
        return redirect("login")

    if request.method == "POST":

        password = request.POST.get("password")

        user = User.objects.get(id=uid)
        user.set_password(password)
        user.save()

        del reset_tokens[token]

        messages.success(request,"Password updated successfully")
        return redirect("login")

    return render(request,"reset_password.html")
