from .models import Notification

def notify(user, text: str):
    Notification.objects.create(user=user, text=text)
