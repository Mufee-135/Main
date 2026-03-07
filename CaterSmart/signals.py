from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Profile, Order, Inventory

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        # Create a profile automatically when a new user is created
        Profile.objects.create(user=instance)
    else:
        # For existing users (like superuser), ensure profile exists
        Profile.objects.get_or_create(user=instance)

@receiver(post_save, sender=Order)
def decrease_inventory_on_payment(sender, instance, **kwargs):
    if instance.payment_status == 'Paid':
        guest_count = instance.booking.event.guest_count
        for menu_item in instance.menu_items.all():
            try:
                inventory = Inventory.objects.get(item_name=menu_item.item_name)
                inventory.quantity_available -= guest_count
                if inventory.quantity_available < 0:
                    inventory.quantity_available = 0  # Prevent negative
                inventory.save()
            except Inventory.DoesNotExist:
                pass  # Item not in inventory, skip
