from django import forms
from .models import Profile, Staff, Order,Notification
from django.contrib.auth.models import User

# Manage Profile + Shift Planning
class StaffProfileForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['phone', 'shift_start', 'shift_end']
        widgets = {
            'shift_start': forms.TimeInput(attrs={'type': 'time'}),
            'shift_end': forms.TimeInput(attrs={'type': 'time'}),
        }


# Update Order Status
class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['order_status']



class SendNotificationForm(forms.ModelForm):

    class Meta:
        model = Notification
        fields = ['recipient', 'title', 'message']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Allow only admin, customer, supplier PROFILES
        self.fields['recipient'].queryset = Profile.objects.filter(
            role__in=['admin', 'customer', 'supplier']
        )