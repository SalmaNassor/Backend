from rest_framework import serializers
from .models import User, Owner, Customer, Property, Purchase, Payment


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'photo', 'role',
            'phone_number', 'gender', 'date_of_birth',
            'address', 'password'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class OwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Owner
        fields = '__all__'


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'name', 'phone']


class PropertySerializer(serializers.ModelSerializer):
    class Meta:
        model = Property
        fields = [
            'propertyID',
            'type',
            'title',
            'price',
            'status',
            'description',
            'location',  # Assuming location is a JSONField
            'image',
            'created_at',
            'updated_at',
        ]


class PurchaseSerializer(serializers.ModelSerializer):
    property = PropertySerializer(read_only=True)
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = Purchase
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    property_id = serializers.IntegerField(write_only=True)
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['control_number', 'date_paid', 'status', 'property_id']

