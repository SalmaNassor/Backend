from rest_framework import serializers
from .models import User, Owner, Customer, Property, Purchase, Payment,OwnerProperty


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
        fields = ['id', 'name', 'email']  


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'user', 'name', 'email', 'phoneNo', 'address']


class PropertySerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = [
           'propertyID',  # tumia default Django id badala ya propertyID
            'type',
            'title',
            'price',
            'status',
            'description',
            'image',
            'location',
            'latitude',
            'longitude',
            'created_at',
            'updated_at',
            'owner',
        ]

    def get_owner(self, obj):
        owner = getattr(obj, 'owner', None)
        if owner:
            return {
                "id": owner.id,
                "name": owner.name,
                "email": owner.email,
            }
        return None

    def get_latitude(self, obj):
        return getattr(obj, "latitude", None)

    def get_longitude(self, obj):
        return getattr(obj, "longitude", None)

    def get_location(self, obj):
        return {
            "lat": getattr(obj, "latitude", None),
            "lng": getattr(obj, "longitude", None),
        }
class PurchaseSerializer(serializers.ModelSerializer):
    purchaseID = serializers.IntegerField(read_only=True)
    property_title = serializers.CharField(source="property.title", read_only=True)
    property_price = serializers.DecimalField(source="property.price", max_digits=12, decimal_places=2, read_only=True)
    property_status = serializers.CharField(source="property.status", read_only=True)
    property_image = serializers.CharField(source="property.image", read_only=True)
    latitude = serializers.FloatField(source="property.latitude", read_only=True)
    longitude = serializers.FloatField(source="property.longitude", read_only=True)
    owner_name = serializers.SerializerMethodField()

    class Meta:
        model = Purchase
        fields = [
            "purchaseID",
            "property_title",
            "property_price",
            "property_status",
            "property_image",
            "latitude",
            "longitude",
            "owner_name",
            "amount",
            "status",
            "date",
        ]

    def get_owner_name(self, obj):
        owner = obj.property.owner
        return owner.name if owner else None
    
class MyPurchaseSerializer(serializers.ModelSerializer):
    property_title = serializers.CharField(source="property.title", read_only=True)
    property_price = serializers.DecimalField(
        source="property.price", max_digits=12, decimal_places=2, read_only=True
    )
    property_image = serializers.CharField(source="property.image", read_only=True)
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()

    class Meta:
        model = Purchase
        fields = [
            "purchaseID",
            "property_title",
            "property_price",
            "property_image",
            "latitude",
            "longitude",
            "amount",
            "status",
            "date",
        ]

    def get_latitude(self, obj):
        return obj.property.latitude if obj.property.latitude is not None else None

    def get_longitude(self, obj):
        return obj.property.longitude if obj.property.longitude is not None else None



class PaymentSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()
    owner_name = serializers.SerializerMethodField()
    property_title = serializers.CharField(source='property.title', read_only=True)
    method_label = serializers.SerializerMethodField()  # optional: label ya method

    class Meta:
        model = Payment
        fields = [
            'id',
            'paidFrom',
            'customer_name',
            'paidTo',
            'owner_name',
            'property',
            'property_title',
            'amount',
            'method',
            'method_label',
            'status',
            'date_paid',
            'control_number',
        ]

    def get_customer_name(self, obj):
        if obj.paidFrom:
            return getattr(obj.paidFrom, 'name', f"Customer {obj.paidFrom.id}")
        return "Unknown Customer"

    def get_owner_name(self, obj):
        if obj.paidTo:
            return getattr(obj.paidTo, 'username', f"Owner {obj.paidTo.id}")
        return "Unknown Owner"

    def get_method_label(self, obj):
        return obj.get_method_display() if obj.method else None