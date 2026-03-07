import re
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import (
    Notification, Package, Profile, Menu, Event, Order, Payment, Report, Staff, Supplier, Feedback, Customer
)

# ===========================
# User Form
# ===========================
class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

# ===========================
# Profile Form
# ===========================
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['role', 'phone', 'address']

# ===========================
# User Registration Form
# ===========================
class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput,
        label='Password',
        help_text="Password must be at least 8 characters long and not too common."
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label='Confirm Password'
    )
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES)
    contact_number = forms.CharField(max_length=15, required=True)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        labels = {
            'username': 'Username',
            'email': 'Email Address',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.help_text = ''

    def clean_password(self):
        password = self.cleaned_data.get('password')
        try:
            validate_password(password)
        except ValidationError as e:
            raise forms.ValidationError(e)
        return password

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError("Email is required.")
        if email != email.lower():
            raise forms.ValidationError("Email must be lowercase.")
        pattern = r'^[a-z0-9._]+@[a-z0-9.-]+\.[a-z]{2,}$'
        if not re.match(pattern, email):
            raise forms.ValidationError("Invalid email format.")
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email

    def clean_contact_number(self):
        contact = self.cleaned_data.get('contact_number')
        if not re.match(r'^\d{10}$', contact):
            raise forms.ValidationError("Enter a valid 10-digit contact number.")
        return contact

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match!")
        return cleaned_data

# ===========================
# Login Form
# ===========================
class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'title': 'Enter your username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'title': 'Enter your password'}))

# ===========================
# Customer Form
# ===========================
class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['address']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
        }

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)  # only for create
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'is_staff', 'is_active']

# ===========================
# Menu Form
# ===========================
class MenuForm(forms.ModelForm):
    class Meta:
        model = Menu
        fields = ['item_name', 'category', 'price', 'availability_status', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }

# ===========================
# Menu Selection Form for Orders
# ===========================
class MenuSelectionForm(forms.Form):
    menu_items = forms.ModelMultipleChoiceField(
        queryset=Menu.objects.filter(availability_status=True),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label="Select Menu Items"
    )

# ===========================
# Event Form
# ===========================
class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['event_type', 'venue', 'event_date', 'guest_count']

        widgets = {
            'event_date': forms.TextInput(
                attrs={
                    'id': 'event_date_picker',
                    'placeholder': 'Select Event Date'
                }
            ),
        }

# ===========================
# Order Form
# ===========================
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['menu_items']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['menu_items'].queryset = Menu.objects.filter(
            availability_status=True
        )



# ===========================
# Staff Form
# ===========================
class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['role', 'shift', 'status', 'assigned_event']
        widgets = {
            'assigned_event': forms.Select(),
        }

# ===========================
# Supplier Form
# ===========================
class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name',   'phone', 'email', 'address']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
        }

# ===========================
# Feedback Form
# ===========================
class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comments']
        widgets = {
            'rating': forms.NumberInput(attrs={
                'min': 1,
                'max': 5,
                'class': 'form-control'
            }),
            'comments': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control'
            }),
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['role', 'phone', 'address']

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['admin', 'report_type', 'details']

class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['recipient', 'title', 'message', 'read_status']

class PackageForm(forms.ModelForm):
    class Meta:
        model = Package
        fields = ['name', 'category', 'description', 'base_price', 'menu_items']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'base_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'menu_items': forms.CheckboxSelectMultiple(),
        }

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['payment_method']
        widgets = {
            'payment_method': forms.Select(
                choices=[
                    ('UPI', 'UPI'),
                    ('Card', 'Debit / Credit Card'),
                    ('NetBanking', 'Net Banking'),
                    ('Cash', 'Cash'),
                ],
                attrs={'class': 'form-control'}
            )
        }

from .models import StockRequest

class StockRequestForm(forms.ModelForm):
    class Meta:
        model = StockRequest
        fields = ['item_name', 'quantity', 'supplier']