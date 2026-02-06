from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from accounts.models import User
from notifications.services import send_notification
from payments.models import Payment
from vendors.models import VendorService
from .models import Order, OrderStatusLog
from .serializers import (
    CustomerOrderDetailSerializer,
    OrderCreateSerializer,
    OrderListSerializer,
    OrderStatusUpdateSerializer
)


# ---------- STATE MACHINE ----------
VALID_TRANSITIONS = {
    Order.Status.CREATED: [Order.Status.ACCEPTED, Order.Status.CANCELLED],
    Order.Status.ACCEPTED: [Order.Status.PICKED_UP],
    Order.Status.PICKED_UP: [Order.Status.WASHING],
    Order.Status.WASHING: [Order.Status.READY],
    Order.Status.READY: [Order.Status.OUT_FOR_DELIVERY],
    Order.Status.OUT_FOR_DELIVERY: [Order.Status.DELIVERED],
}


# ---------- CUSTOMER ----------
class CustomerOrderCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        if user.role != User.Roles.CUSTOMER:
            return Response(
                {"error": "Only customers can place orders"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vendor_service = serializer.validated_data['vendor_service']
        vendor = vendor_service.vendor

        estimated_price = (
            serializer.validated_data['estimated_quantity']
            * vendor_service.price
        )

        order = Order.objects.create(
            customer=user,
            vendor=vendor,
            vendor_service=vendor_service,
            estimated_quantity=serializer.validated_data['estimated_quantity'],
            estimated_price=estimated_price,
            pickup_address=serializer.validated_data['pickup_address'],
            pickup_slot=serializer.validated_data['pickup_slot'],
        )

       

        OrderStatusLog.objects.create(
            order=order,
            status=Order.Status.CREATED,
            changed_by=user
        )

        Payment.objects.create(
                order=order,
                amount=estimated_price,
                status=Payment.Status.INITIATED,
                escrow_status=Payment.EscrowStatus.HOLD
        )

        return Response(
            {"order_id": order.id, "estimated_price": estimated_price},
            status=status.HTTP_201_CREATED
        )


# ---------- VENDOR ----------
class VendorOrderListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendors allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        vendor = user.vendor_profile
        orders = Order.objects.filter(vendor=vendor).order_by('-created_at')

        return Response(OrderListSerializer(orders, many=True).data)


class VendorOrderActionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendors allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            order = Order.objects.get(id=order_id, vendor=user.vendor_profile)
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        next_status = serializer.validated_data['next_status']

        if next_status not in VALID_TRANSITIONS.get(order.status, []):
            return Response(
                {"error": "Invalid status transition"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = next_status
        order.save()

        OrderStatusLog.objects.create(
            order=order,
            status=next_status,
            changed_by=user
        )




# ----- NOTIFICATIONS -----
        customer = order.customer
        vendor = order.vendor

        if next_status == Order.Status.ACCEPTED:
            send_notification(
                order,
                channel='SMS',
                recipient=customer.mobile,
                message=f"Your laundry order #{order.id} has been accepted.",
                event_key='ORDER_ACCEPTED'
        )

        if next_status == Order.Status.PICKED_UP:
            send_notification(
                order,
                channel='SMS',
                recipient=customer.mobile,
                message=f"Laundry order #{order.id} has been picked up.",
                event_key='ORDER_PICKED_UP'
            )   
        if next_status == Order.Status.DELIVERED:
            send_notification(
                order,
                channel='SMS',
                recipient=customer.mobile,
                message=f"Order #{order.id} delivered. Thank you!",
                event_key='ORDER_DELIVERED'
            )
            send_notification(
                order,
                channel='SMS',
                recipient=vendor.owner.mobile,
                message=f"Order #{order.id} delivered. Payout processed.",
                event_key='VENDOR_PAYOUT'
            )

        
# -------- ESCROW RELEASE --------
        if next_status == Order.Status.DELIVERED:
            payment = order.payment

            if payment.status == Payment.Status.SUCCESS and payment.escrow_status == Payment.EscrowStatus.HOLD:
                from payments.models import VendorWallet, VendorWalletTransaction

                vendor = order.vendor
                wallet, _ = VendorWallet.objects.get_or_create(vendor=vendor)

        # Platform commission (example: 10%)
                commission_rate = 0.10
                commission_amount = payment.amount * commission_rate
                vendor_amount = payment.amount - commission_amount

                wallet.balance += vendor_amount
                wallet.save()

                VendorWalletTransaction.objects.create(
                    wallet=wallet,
                    amount=vendor_amount,
                    txn_type=VendorWalletTransaction.Type.CREDIT,
                    reference=f"Order #{order.id} payout"
                )   
                payment.escrow_status = Payment.EscrowStatus.RELEASED
                payment.save()

        return Response(
            {"message": f"Order moved to {next_status}"},
            status=status.HTTP_200_OK
        )



# ---------- CUSTOMER TRACKING ----------
class CustomerOrderListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.role != User.Roles.CUSTOMER:
            return Response(
                {"error": "Only customers allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        orders = Order.objects.filter(customer=user).order_by('-created_at')
        return Response(OrderListSerializer(orders, many=True).data)


class CustomerOrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        user = request.user

        try:
            order = Order.objects.get(id=order_id, customer=user)
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(CustomerOrderDetailSerializer(order).data)


# ---------- VENDOR DASHBOARD ----------
class VendorDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendors allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        vendor = user.vendor_profile
        qs = Order.objects.filter(vendor=vendor)

        data = {
            "total_orders": qs.count(),
            "created": qs.filter(status=Order.Status.CREATED).count(),
            "accepted": qs.filter(status=Order.Status.ACCEPTED).count(),
            "washing": qs.filter(status=Order.Status.WASHING).count(),
            "out_for_delivery": qs.filter(status=Order.Status.OUT_FOR_DELIVERY).count(),
            "delivered": qs.filter(status=Order.Status.DELIVERED).count(),
        }

        return Response(data)


class VendorOrdersByStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, status_value):
        user = request.user

        if user.role != User.Roles.VENDOR:
            return Response(
                {"error": "Only vendors allowed"},
                status=status.HTTP_403_FORBIDDEN
            )

        vendor = user.vendor_profile
        orders = Order.objects.filter(
            vendor=vendor,
            status=status_value
        ).order_by('-created_at')

        return Response(OrderListSerializer(orders, many=True).data)
