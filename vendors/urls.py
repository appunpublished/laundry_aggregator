from django.urls import path
from .views import PublicVendorServiceListView, ServiceMasterListView, VendorOnboardView, VendorProfileView, VendorServiceListCreateView, VendorUpgradeView

urlpatterns = [
    path('onboard/', VendorOnboardView.as_view()),
    path('me/', VendorProfileView.as_view()),
    path('upgrade/', VendorUpgradeView.as_view()),
     path('services/master/', ServiceMasterListView.as_view()),
    path('services/', VendorServiceListCreateView.as_view()),
     path("services/public/", PublicVendorServiceListView.as_view()),
]
