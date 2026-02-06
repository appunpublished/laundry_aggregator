from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Vendor,Service, VendorService
from .serializers import PublicVendorServiceSerializer, VendorCreateSerializer, VendorDetailSerializer
from accounts.models import User

from .serializers_services import (
    ServiceListSerializer,
    VendorServiceCreateUpdateSerializer,
    VendorServiceListSerializer
)


class VendorOnboardView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendor accounts can onboard"},
                status=status.HTTP_403_FORBIDDEN
            )

        if hasattr(user, 'vendor_profile'):
            return Response(
                {"error": "Vendor profile already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = VendorCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vendor = serializer.save(user=user)

        return Response(
            VendorDetailSerializer(vendor).data,
            status=status.HTTP_201_CREATED
        )


class VendorProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Not a vendor"},
                status=status.HTTP_403_FORBIDDEN
            )

        if not hasattr(user, 'vendor_profile'):
            return Response(
                {"error": "Vendor profile not created"},
                status=status.HTTP_404_NOT_FOUND
            )

        vendor = user.vendor_profile
        return Response(VendorDetailSerializer(vendor).data)



class VendorUpgradeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        if user.role == User.Roles.VENDOR:
            return Response(
                {"error": "User is already a vendor"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.role = User.Roles.VENDOR
        user.save()

        return Response(
            {"message": "User upgraded to vendor"},
            status=status.HTTP_200_OK
        )


class ServiceMasterListView(APIView):
    """
    List all active services (Wash, Dry Clean, etc.)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        services = Service.objects.filter(is_active=True)
        return Response(ServiceListSerializer(services, many=True).data)


class VendorServiceListCreateView(APIView):
    """
    Vendor: list own services or add/update pricing
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendors allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        vendor = user.vendor_profile
        services = VendorService.objects.filter(vendor=vendor)

        return Response(
            VendorServiceListSerializer(services, many=True).data
        )

    def post(self, request):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendors allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        vendor = user.vendor_profile

        serializer = VendorServiceCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = serializer.validated_data['service']

        vendor_service, _ = VendorService.objects.update_or_create(
            vendor=vendor,
            service=service,
            defaults=serializer.validated_data
        )

        return Response(
            VendorServiceListSerializer(vendor_service).data,
            status=status.HTTP_201_CREATED
        )
    

class PublicVendorServiceListView(APIView):
    permission_classes = []  # PUBLIC

    def get(self, request):
        qs = VendorService.objects.filter(is_active=True)
        serializer = PublicVendorServiceSerializer(qs, many=True)
        return Response(serializer.data)