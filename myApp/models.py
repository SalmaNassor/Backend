from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.postgres.fields import JSONField
import uuid
from django.utils import timezone

# Choices definitions
PROPERTY_TYPES = [
    ('house', 'House'),
    ('plot', 'Plot'),
]

STATUS_CHOICES = [
    ('available', 'Available'),
    ('sold', 'Sold'),
    ('pending', 'Pending'),
    ('approved', 'Approved'),  
]
PAYMENT_METHODS = [
    ('bank', 'Bank Transfer'),
    ('credit_card', 'Credit Card'),  
]


PURCHASE_METHODS = [
    ('cash', 'Cash'),
    ('installment', 'Installment'),
]

PURCHASE_STATUS = [
    ('pending', 'Pending'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]

PAYMENT_STATUS = [
    ('pending', 'Pending'),
    ('completed', 'Completed'),
]

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('owner', 'Owner'),
        ('customer', 'Customer'),
    )

    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    )

    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    date_of_birth = models.DateField(blank=True, null=True)
    photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)


    def __str__(self):
        return f"{self.username} ({self.role})"

class Owner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owner_profile')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    properties = models.ManyToManyField('Property', through='OwnerProperty')

    def __str__(self):
        return self.name


class Customer(models.Model):    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phoneNo = models.CharField(max_length=15)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Property(models.Model):
    propertyID = models.AutoField(primary_key=True)
    type = models.CharField(max_length=50, choices=PROPERTY_TYPES)
    title = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending')
    description = models.TextField()
    image = models.CharField(max_length=255)
    latitude = models.FloatField(null=True, blank=True)   # <--- mpya
    longitude = models.FloatField(null=True, blank=True)  # <--- mpya
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    @property
    def owner(self):
        owner_property = OwnerProperty.objects.filter(property=self).first()
        return owner_property.owner if owner_property else None



class OwnerProperty(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE)
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.owner.name} - {self.property.title}"


class Purchase(models.Model):
    purchaseID = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    property = models.ForeignKey(Property, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=20, choices=PURCHASE_METHODS)
    status = models.CharField(max_length=20, choices=PURCHASE_STATUS)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Purchase {self.purchaseID} by {self.customer.name}"


class Payment(models.Model):
    property = models.ForeignKey('Property', on_delete=models.CASCADE)
    paidFrom = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, related_name='payments_made')
    paidTo = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_payments')
    date_paid = models.DateTimeField(default=timezone.now)
    control_number = models.CharField(max_length=20, blank=True, null=True)
    amount = models.DecimalField(max_digits=20, decimal_places=2, default=0.00)
    method = models.CharField(max_length=50, choices=PAYMENT_METHODS) 
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='completed')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.id} for {self.property.title} by {self.paidFrom.name}"
