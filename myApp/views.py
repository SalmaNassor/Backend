from rest_framework import generics, permissions, status, serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.contrib.auth import authenticate
import random

from .models import *
from .serializers import *

# ---------------- Utility ----------------

def generate_control_number_value(prefix="200007"):
    if not isinstance(prefix, str) or len(prefix) != 6 or not prefix.isdigit():
        raise ValueError("Prefix must be a string of 6 digits.")
    random_part = "".join(str(random.randint(0, 9)) for _ in range(7))
    return f"{prefix}{random_part}"


@api_view(['POST'])
def generate_control_number(request):
    data = request.data
    phone_number = data.get("phone_number")
    property_id = data.get("property_id")
    prefix = data.get("prefix", "200007")

    if not phone_number or len(phone_number) != 9 or not phone_number.isdigit():
        return Response({"error": "Phone number must be exactly 9 digits."}, status=status.HTTP_400_BAD_REQUEST)

    if not property_id:
        return Response({"error": "property_id is required."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        property_obj = Property.objects.get(propertyID=property_id)
    except Property.DoesNotExist:
        return Response({"error": "Property not found."}, status=status.HTTP_404_NOT_FOUND)

    try:
        control_number = generate_control_number_value(prefix)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    instructions = f"Please pay for the property '{property_obj.title}' using Control Number: {control_number}"
    return Response({"control_number": control_number, "instructions": instructions}, status=status.HTTP_200_OK)

# ---------------- User Views ----------------

class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

# ---------------- Owner Views ----------------

class OwnerListCreateView(generics.ListCreateAPIView):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    permission_classes = [permissions.AllowAny]

class OwnerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    permission_classes = [permissions.AllowAny]

# ---------------- Customer Views ----------------

class CustomerListCreateView(generics.ListCreateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.AllowAny]

class CustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.AllowAny]

# ---------------- Property Views ----------------

class PropertyListCreateView(generics.ListCreateAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        image_url = self.request.data.get('image')
        if not image_url:
            raise serializers.ValidationError({'image': 'This field is required.'})
        serializer.save(image=image_url)

class PropertyDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    permission_classes = [permissions.AllowAny]

class PropertyApproveView(generics.UpdateAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    permission_classes = [permissions.AllowAny]

    def patch(self, request, *args, **kwargs):
        property_instance = self.get_object()
        property_instance.status = 'approved'
        property_instance.save()
        serializer = self.get_serializer(property_instance)
        return Response(serializer.data)

# ---------------- Purchase Views ----------------

class PurchaseListCreateView(generics.ListCreateAPIView):
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Purchase.objects.all()
        customer_id = self.request.query_params.get('customer')
        if customer_id:
            queryset = queryset.filter(customer__id=customer_id)
        return queryset

class PurchaseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.AllowAny]

class MyPurchasesAPIView(generics.ListAPIView):
    serializer_class = MyPurchaseSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        customer_id = self.request.query_params.get("customer")
        queryset = Purchase.objects.filter(status="completed")
        if customer_id:
            queryset = queryset.filter(customer__id=customer_id)
        return queryset

# ---------------- Payment Views ----------------

class PaymentListCreateView(generics.ListCreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.AllowAny]

class PaymentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.AllowAny]

class MakePaymentAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        data = request.data
        property_id = data.get("property")
        paid_from_id = data.get("paidFrom")
        paid_to_id = data.get("paidTo")
        amount_raw = data.get("amount")
        method = data.get("method")
        control_number = data.get("control_number", None)

        # Validate Customer (payer)
        try:
            paid_from_obj = Customer.objects.get(pk=paid_from_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer (payer) not found."}, status=404)

        # Validate Property
        try:
            property_obj = Property.objects.get(pk=property_id)
        except Property.DoesNotExist:
            return Response({"error": "Property not found."}, status=404)

        # Validate Owner (payee)
        try:
            paid_to_obj = Owner.objects.get(pk=paid_to_id)
        except Owner.DoesNotExist:
            return Response({"error": "Owner (payee) not found."}, status=404)

        # Validate Amount
        try:
            amount = float(amount_raw)
        except (TypeError, ValueError):
            return Response({"error": "Invalid amount."}, status=400)

        # Create Payment
        payment = Payment.objects.create(
            property=property_obj,
            paidFrom=paid_from_obj,
            paidTo=paid_to_obj,
            amount=amount,
            method=method,
            control_number=control_number,
            status="completed"
        )

        serializer = PaymentSerializer(payment)
        return Response(serializer.data, status=201)

# ---------------- Login View ----------------

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user:
            return Response({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role
            })
        return Response({"error": "Invalid credentials"}, status=401)
