from django.urls import path
from .views import (
    CustomerOrderCreateView,
    VendorOrderListView,
    VendorOrderActionView,
    CustomerOrderListView,
    CustomerOrderDetailView,
    VendorDashboardView,
    VendorOrdersByStatusView,   
)

urlpatterns = [
    path('customer/create/', CustomerOrderCreateView.as_view()),
    path('vendor/', VendorOrderListView.as_view()),
    path('vendor/<int:order_id>/status/', VendorOrderActionView.as_view()),

      # Customer
    path('customer/', CustomerOrderListView.as_view()),
    path('customer/<int:order_id>/', CustomerOrderDetailView.as_view()),

    # Vendor
    path('vendor/dashboard/', VendorDashboardView.as_view()),
    path('vendor/status/<str:status_value>/', VendorOrdersByStatusView.as_view()),
]
