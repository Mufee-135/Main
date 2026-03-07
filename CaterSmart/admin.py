from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django import forms
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import Booking, Profile, Admin, Customer, Menu, Order, Event, Package
from .models import *

# Inline display of Profile fields in User admin
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'

# Custom form for UserAdmin with email validation
class UserAdminForm(forms.ModelForm):
    class Meta:
        model = User
        fields = '__all__'

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            try:
                validate_email(email)
            except ValidationError:
                raise forms.ValidationError("Invalid email format!")
        return email

# Custom UserAdmin to show role
class UserAdmin(BaseUserAdmin):
    form = UserAdminForm
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'is_staff', 'get_role')

    def get_role(self, obj):
        return obj.profile.role
    get_role.short_description = 'Role'  # Column name in admin panel

# Unregister the default User admin and register the new one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# Register your models here.
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
admin.site.register(Customer)
admin.site.register(Admin)
admin.site.register(Menu)
admin.site.register(Order)
admin.site.register(Event)
admin.site.register(Package)
admin.site.register(Booking)
admin.site.register(Payment)

# @admin.register(Event)
# class EventAdmin(admin.ModelAdmin):
#     list_display = ('event_type', 'date', 'location', 'customer')
#     list_filter = ('event_type', 'date')
#     search_fields = ('event_type', 'location', 'customer__user__username')
# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#     list_display = ('customer', 'event', 'total_price', 'status')
#     list_filter = ('status',)
#     search_fields = ('customer__user__username', 'event__event_type')
