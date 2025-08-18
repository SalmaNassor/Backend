from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Payment
from django.core.mail import send_mail

@receiver(post_save, sender=Payment)
def notify_admin_when_paid(sender, instance, created, **kwargs):
    # Hii itafanya kazi tu kama malipo yamekamilika
    if instance.status and instance.status.lower() == 'completed':
        send_mail(
            'Payment Completed',
            f'Property "{instance.property.title}" has been paid by {instance.paidFrom.name}. Please take action.',
            'noreply@yourapp.com',  # tumia email yako ya kutuma
            ['salmnassor15@gmail.com'],  # email ya admin
            fail_silently=False,
        )
