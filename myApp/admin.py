from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    Owner,
    Customer,
    Property,
    OwnerProperty,
    Purchase,
    Payment
)
from .forms import CustomUserCreationForm, CustomUserChangeForm

class CustomUserAdmin(BaseUserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = User

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'password1', 'password2', 'role',
                'phone_number', 'address', 'date_of_birth', 'gender', 'photo'
            ),
        }),
    )

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal info', {'fields': ('role', 'phone_number', 'address', 'date_of_birth', 'gender', 'photo')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

    list_display = ('username', 'email', 'role', 'is_staff')
    search_fields = ('username', 'email')
    ordering = ('id',)

# class PaymentAdmin(admin.ModelAdmin):
#     list_display = ('id', 'customer', 'property', 'amount', 'status', 'created_at')
#     list_filter = ('status', 'created_at')
#     search_fields = ('customer__user__username', 'property__title')

# Register models
admin.site.register(User, CustomUserAdmin)
admin.site.register(Owner)
admin.site.register(Customer)
admin.site.register(Property)
admin.site.register(OwnerProperty)
admin.site.register(Purchase)
admin.site.register(Payment, )
