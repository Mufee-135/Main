from typing import Self
from django.db import models
from django.contrib.auth.models import User
from django.forms import ValidationError

# ------------------------------
# Profile (Extended User Model)
# ------------------------------
class Profile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('customer', 'Customer'),
        ('staff', 'Staff'),
        ('supplier', 'Supplier'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


# ------------------------------
# Admin Model
# ------------------------------
class Admin(models.Model):
    user = models.OneToOneField(Profile, on_delete=models.CASCADE, limit_choices_to={'role': 'admin'})
    admin_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)

    def __str__(self):
        return f"Admin: {self.user.user.username}"


# ------------------------------
# Customer
# ------------------------------
class Customer(models.Model):
    user = models.OneToOneField(Profile, on_delete=models.CASCADE, limit_choices_to={'role': 'customer'})
    address = models.TextField()

    def __str__(self):
        return self.user.user.username


# ------------------------------
# Menu Items
# ------------------------------
class Menu(models.Model):
    item_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    availability_status = models.BooleanField(default=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.item_name


# ------------------------------
# Events
# ------------------------------
class Event(models.Model):
    EVENT_TYPES = [
        ('Wedding', 'Wedding'),
        ('Birthday', 'Birthday'),
        ('Corporate', 'Corporate'),
    ]

    event_type = models.CharField(max_length=100, choices=EVENT_TYPES)
    venue = models.CharField(max_length=150)
    event_date = models.DateField()
    guest_count = models.IntegerField()

    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Booked', 'Booked'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Available')

    def __str__(self):
        return f"{self.event_type} at {self.venue} on {self.event_date}"


# ------------------------------
# Supplier
# ------------------------------
class Supplier(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='supplier',
        null=True,
        blank=True
    )
    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()

    def __str__(self):
        return self.name


# ------------------------------
# Inventory
# ------------------------------
class Inventory(models.Model):
    item_name = models.CharField(max_length=100)
    quantity_available = models.IntegerField()
    reorder_level = models.IntegerField()
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)

    def __str__(self):
        return self.item_name


# ------------------------------
# Staff
# ------------------------------
class Staff(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    role = models.CharField(
        max_length=100,
        choices=[
            ('Chef', 'Chef'),
            ('Cleaner', 'Cleaner'),
            ('Server', 'Server'),
            ('Manager', 'Manager'),
        ]
    )

    # Proper Shift Planning
    shift = models.CharField(
        max_length=50,
        choices=[
            ('Morning', 'Morning'),
            ('Evening', 'Evening'),
            ('Night', 'Night'),
        ],
        blank=True,
        null=True
    )

    shift_start = models.TimeField(blank=True, null=True)
    shift_end = models.TimeField(blank=True, null=True)

    # Contact info (Professional addition)
    phone = models.CharField(max_length=15, blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ('Active', 'Active'),
            ('Inactive', 'Inactive'),
        ],
        default='Active'
    )

    assigned_event = models.ForeignKey(
        Event,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

# ------------------------------
# ------------------------------
# Order
# ------------------------------
class Order(models.Model):
    customer = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'customer'}
    )

    booking = models.OneToOneField(
        'Booking',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='order'
    )

    menu_items = models.ManyToManyField(Menu, blank=True)

    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment_status = models.CharField(max_length=50, default='Pending')
    order_status = models.CharField(max_length=50, default='In Progress')

    def calculate_total_amount(self):
     per_plate_total = sum(item.price for item in self.menu_items.all())

     guest_count = self.booking.event.guest_count  # 👈 from Event

     self.total_amount = per_plate_total * guest_count
     self.save()


    def __str__(self):
        return f"Order #{self.id} - {self.customer.user.username}"




# ------------------------------
# Payment
# ------------------------------
class Payment(models.Model):
    PAYMENT_STATUS = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    order = models.ForeignKey(
        'Order',                 # ← string reference (IMPORTANT)
        on_delete=models.CASCADE,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=50
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='Pending'
    )

    receipt_number = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Payment for Order #{self.order.id} - {self.status}"


# ------------------------------
# Feedback
# ------------------------------
class Feedback(models.Model):
    customer = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'customer'}
    )

    booking = models.OneToOneField(   # 🔑 only one feedback per booking
        'Booking',
        on_delete=models.CASCADE
    )

    rating = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)]
    )

    comments = models.TextField()

    feedback_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.customer.user.username}"

    def clean(self):
        # Only validate booking-related fields if booking is set
        if self.booking_id:  # Check if booking is assigned
            if self.booking.status != 'Completed':
                raise ValidationError("Feedback allowed only after booking completion")

            if self.booking.order.payment_status != 'Paid':
                raise ValidationError("Feedback allowed only after payment completion")



# ------------------------------
# Notification
# ------------------------------
class Notification(models.Model):
    recipient = models.ForeignKey(Profile, on_delete=models.CASCADE)
    sender = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True, blank=True, related_name='sent_notifications')
    title = models.CharField(max_length=100)
    message = models.TextField()

    sender_role = models.CharField(
        max_length=20,
        choices=[
            ('admin', 'Admin'),
            ('staff', 'Staff'),
            ('supplier', 'Supplier'),
            ('system', 'System'),
        ],
        default='system'   # ✅ SAFE DEFAULT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    read_status = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification to {self.recipient.user.username}"


# ------------------------------
# Report Model (Added)
# ------------------------------
class Report(models.Model):
    REPORT_TYPES = [
        ('Sales', 'Sales Report'),
        ('Inventory', 'Inventory Report'),
        ('Event', 'Event Report'),
        ('Feedback', 'Feedback Report'),
    ]

    admin = models.ForeignKey(Profile, on_delete=models.CASCADE, limit_choices_to={'role': 'admin'})
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    generated_on = models.DateTimeField(auto_now_add=True)
    details = models.TextField()

    def __str__(self):
        return f"{self.report_type} by {self.admin.user.username}"

class Booking(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
    ]

    customer = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'customer'}
    )
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.customer.user.username} - {self.event.event_type}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.status == 'Approved':
            self.event.status = 'Booked'
        elif self.status == 'Completed':
            self.event.status = 'Completed'
        elif self.status == 'Rejected':
            self.event.status = 'Available'

        self.event.save()


class Package(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    menu_items = models.ManyToManyField(Menu, blank=True)

    def __str__(self):
        return self.name
    
class StockRequest(models.Model):
    item_name = models.CharField(max_length=100)
    quantity = models.IntegerField()

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)

    status = models.CharField(
        max_length=20,
        choices=[
            ('Pending', 'Pending'),
            ('Accepted', 'Accepted'),
            ('Delivered', 'Delivered'),
            ('Rejected', 'Rejected'),
        ],
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item_name} - {self.supplier.user.username}"