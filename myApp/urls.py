from django.urls import path
from .views import (
    LoginView,  
    OwnerListCreateView, OwnerDetailView,
    CustomerListCreateView, CustomerDetailView,
    PropertyListCreateView, PropertyDetailView, PropertyApproveView,
    PurchaseListCreateView, PurchaseDetailView,
    MakePaymentAPIView, PaymentListCreateView, PaymentDetailView,
    UserListCreateView, UserDetailView,
    generate_control_number
)

urlpatterns = [

    path('generate-control-number/', generate_control_number, name='generate-control-number'),
   

    
    path('users/login/', LoginView.as_view(), name='login'),

   
    path('owners/', OwnerListCreateView.as_view(), name='owner-list-create'),
    path('owners/<int:pk>/', OwnerDetailView.as_view(), name='owner-detail'),

   
    path('customers/', CustomerListCreateView.as_view(), name='customer-list-create'),
    path('customers/<int:pk>/', CustomerDetailView.as_view(), name='customer-detail'),

 
    path('properties/', PropertyListCreateView.as_view(), name='property-list'),
    path('properties/<int:pk>/', PropertyDetailView.as_view(), name='property-detail'),
    path('properties/<int:pk>/approve/', PropertyApproveView.as_view(), name='property-approve'),


    path('purchases/', PurchaseListCreateView.as_view(), name='purchase-list-create'),
    path('purchases/<int:pk>/', PurchaseDetailView.as_view(), name='purchase-detail'),

   
    path('payments/make/', MakePaymentAPIView.as_view(), name='make-payment'),
    path('payments/', PaymentListCreateView.as_view(), name='payment-list-create'),
    path('payments/<int:pk>/', PaymentDetailView.as_view(), name='payment-detail'),

  
    path('users/', UserListCreateView.as_view(), name='user-list-create'),
    path('users/<int:pk>/', UserDetailView.as_view(), name='user-detail'),
]
