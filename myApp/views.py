from django.shortcuts import render
from rest_framework import generics
from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view
from django.contrib.auth import authenticate
import logging
import random
from .models import *
from .serializers import *

class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


logger = logging.getLogger(__name__)

def generate_control_number_value(prefix="200007"):
    # Validate prefix: lazima iwe string ya tarakimu 6
    if not isinstance(prefix, str) or len(prefix) != 6 or not prefix.isdigit():
        raise ValueError("Prefix lazima iwe string ya tarakimu 6.")

    random_part = "".join(str(random.randint(0, 9)) for _ in range(7))
    return f"{prefix}{random_part}"   

@api_view(['POST'])
def generate_control_number(request):
    logger.debug("Request data: %s", request.data)
    data = request.data

    phone_number = data.get("phone_number")
    property_id = data.get("property_id")
    prefix = data.get("prefix", "200007")  # default prefix 6 digits

    # Validate phone number (9 digits)
    if not phone_number or len(phone_number) != 9 or not phone_number.isdigit():
        return Response({"error": "Phone number lazima iwe tarakimu 9."}, status=status.HTTP_400_BAD_REQUEST)

    # Validate property_id
    if not property_id:
        return Response({"error": "property_id ni lazima itolewe."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        property_obj = Property.objects.get(propertyID=property_id)
    except Property.DoesNotExist:
        return Response({"error": "Property haipo."}, status=status.HTTP_404_NOT_FOUND)

    # Validate prefix
    if not isinstance(prefix, str) or len(prefix) != 6 or not prefix.isdigit():
        return Response({"error": "Prefix lazima iwe string ya tarakimu 6."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        control_number = generate_control_number_value(prefix)
        logger.debug(f"Generated control number {control_number} for property {property_id}")
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    instructions = (
        f"Tafadhali lipa malipo ya property '{property_obj.title}' "
        f"ukitumia Control Number: {control_number}"
    )

    return Response({
        "control_number": control_number,
        "instructions": instructions
    }, status=status.HTTP_200_OK)


class OwnerListCreateView(generics.ListCreateAPIView):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    permission_classes = [permissions.AllowAny]

class OwnerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    permission_classes = [permissions.AllowAny]


class CustomerListCreateView(generics.ListCreateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.AllowAny]

class CustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.AllowAny]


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
        property_instance.status = 'Approved'
        property_instance.save()
        serializer = self.get_serializer(property_instance)
        return Response(serializer.data)


class PurchaseListCreateView(generics.ListCreateAPIView):
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Purchase.objects.all()  # Tunatoa filter ya user

class PurchaseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.AllowAny]


class MakePaymentAPIView(generics.CreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.AllowAny]

class PaymentListCreateView(generics.ListCreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.AllowAny]

class PaymentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.AllowAny]


# # views.py
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from django.contrib.auth import authenticate
# from rest_framework import status
# from .serializers import UserSerializer

class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user is not None:
            serializer = UserSerializer(user)
            return Response({
                "id": user.id,  
                "username": user.username,
                "email": user.email,
                "role": user.role
            })
        else:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
