from django.apps import AppConfig


class CatersmartConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'CaterSmart'
def ready(self):
    import CaterSmart.signals
    

