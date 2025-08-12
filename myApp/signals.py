from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Payment
from django.core.mail import send_mail

@receiver(post_save, sender=Payment)
def notify_admin_when_paid(sender, instance, created, **kwargs):
    if instance.is_paid:
        send_mail(
            'Payment Completed',
            f'Property "{instance.property.title}" has been paid by {instance.user.username}. Please take action.',
            'noreply@yourapp.com',
            ['salmnassor15@gmail.com'],  # Badilisha kwa email halisi ya admin
            fail_silently=False,
        )
