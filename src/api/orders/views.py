from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.orders.serializers import (
    CheckoutSerializer,
    OrderDetailSerializer,
    OrderFundAssignmentCancelSerializer,
    OrderFundAssignmentSerializer,
    OrderItemQuantityReduceSerializer,
    OrderItemRemoveSerializer,
    OrderItemsAdditionSerializer,
    OrderListSerializer,
    OrderStatusUpdateSerializer,
)
from shop_epower.cart.models import Cart
from shop_epower.orders.models import (
    Order,
    OrderFundAssignment,
    OrderItem,
)
from shop_epower.orders.services import (
    add_order_items,
    assign_order_funds,
    cancel_new_order,
    cancel_order_fund_assignment,
    create_order_from_cart,
    reduce_order_item_quantity,
    remove_order_item,
    update_order_status_by_manager,
)
from shop_epower.payments.services import validate_payment_method_for_delivery


def is_manager_or_admin(user):
    return user.role in ("manager", "admin")

class CheckoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            cart = Cart.objects.get(
                user=request.user,
                is_active=True,
            )
        except Cart.DoesNotExist:
            return Response(
                {"detail": gettext("Active cart not found")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        delivery_method = request.data.get(
            "delivery_method",
            "pickup",
        )

        delivery_provider = request.data.get(
            "delivery_provider",
            "",
        )

        delivery_address = request.data.get(
            "delivery_address",
            "",
        )

        delivery_comment = request.data.get(
            "delivery_comment",
            "",
        )

        payment_method = serializer.validated_data.get(
            "payment_method",
            "",
        )

        try:
            validate_payment_method_for_delivery(
                delivery_method=delivery_method,
                payment_method=payment_method,
            )

            order = create_order_from_cart(
                user=request.user,
                cart=cart,
                payment_method=payment_method,
                delivery_method=delivery_method,
                delivery_provider=delivery_provider,
                delivery_address=delivery_address,
                delivery_comment=delivery_comment,
            )

        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "order_id": order.id,
                "total_price": str(order.total_price),
            },
            status=status.HTTP_201_CREATED,
        )

class OrderListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = (
            Order.objects
            .filter(user=request.user)
            .order_by("-created_at")
        )

        serializer = OrderListSerializer(
            orders,
            many=True,
        )

        return Response(serializer.data)


class OrderDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        order = get_object_or_404(
            Order.objects.prefetch_related("items"),
            id=order_id,
            user=request.user,
        )

        serializer = OrderDetailSerializer(order)

        return Response(serializer.data)


class OrderCancelAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        order = get_object_or_404(
            Order,
            id=order_id,
            user=request.user,
        )

        try:
            cancel_new_order(
                order=order,
                user=request.user,
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"detail": gettext("Order cancelled successfully.")},
            status=status.HTTP_200_OK,
        )

class ManagerOrderListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        orders = (
            Order.objects
            .select_related("user")
            .order_by("-created_at")
        )

        serializer = OrderListSerializer(
            orders,
            many=True,
        )

        return Response(serializer.data)


class ManagerOrderDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        order = get_object_or_404(
            Order.objects
            .select_related("user")
            .prefetch_related("items"),
            id=order_id,
        )

        serializer = OrderDetailSerializer(order)

        return Response(serializer.data)

@extend_schema(
    request=OrderStatusUpdateSerializer,
    responses=OrderDetailSerializer,
)
class ManagerOrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = OrderStatusUpdateSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        order = get_object_or_404(
            Order,
            id=order_id,
        )

        try:
            update_order_status_by_manager(
                order=order,
                user=request.user,
                new_status=serializer.validated_data["status"],
                cancellation_reason=serializer.validated_data.get(
                    "cancellation_reason",
                    "",
                ),
                cancellation_comment=serializer.validated_data.get(
                    "cancellation_comment",
                    "",
                ),
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.refresh_from_db()

        return Response(
            OrderDetailSerializer(order).data,
            status=status.HTTP_200_OK,
        )


class ManagerOrderFundAssignmentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        order = get_object_or_404(
            Order,
            pk=order_id,
        )

        serializer = OrderFundAssignmentSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            assignment = assign_order_funds(
                order=order,
                amount=serializer.validated_data["amount"],
                operation_key=serializer.validated_data["operation_key"],
                created_by=request.user,
                comment=serializer.validated_data["comment"],
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "id": assignment.pk,
                "order_id": assignment.order_id,
                "amount": str(assignment.amount),
            },
            status=status.HTTP_201_CREATED,
        )


class ManagerOrderFundAssignmentCancelAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, assignment_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        assignment = get_object_or_404(
            OrderFundAssignment,
            pk=assignment_id,
        )

        serializer = OrderFundAssignmentCancelSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            reversal = cancel_order_fund_assignment(
                assignment=assignment,
                operation_key=serializer.validated_data["operation_key"],
                created_by=request.user,
                comment=serializer.validated_data["comment"],
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "assignment_id": assignment.pk,
                "reversal_id": reversal.pk,
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(
    request=OrderItemQuantityReduceSerializer,
    responses=OrderDetailSerializer,
)
class ManagerOrderItemQuantityReduceAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, item_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        order_item = get_object_or_404(
            OrderItem.objects.select_related("order"),
            pk=item_id,
        )

        serializer = OrderItemQuantityReduceSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            reduce_order_item_quantity(
                order_item=order_item,
                new_quantity=serializer.validated_data["new_quantity"],
                changed_by=request.user,
                reason=serializer.validated_data["reason"],
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = order_item.order
        order.refresh_from_db()

        return Response(
            OrderDetailSerializer(order).data,
            status=status.HTTP_200_OK,
        )


@extend_schema(
    request=OrderItemRemoveSerializer,
    responses=OrderDetailSerializer,
)
class ManagerOrderItemRemoveAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, item_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        order_item = get_object_or_404(
            OrderItem.objects.select_related("order"),
            pk=item_id,
        )
        order = order_item.order

        serializer = OrderItemRemoveSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            remove_order_item(
                order_item=order_item,
                changed_by=request.user,
                reason=serializer.validated_data["reason"],
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.refresh_from_db()

        return Response(
            OrderDetailSerializer(order).data,
            status=status.HTTP_200_OK,
        )


@extend_schema(
    request=OrderItemsAdditionSerializer,
    responses=OrderDetailSerializer,
)
class ManagerOrderItemsAddAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        if not is_manager_or_admin(request.user):
            return Response(
                {"detail": gettext("Permission denied.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        order = get_object_or_404(
            Order,
            pk=order_id,
        )

        serializer = OrderItemsAdditionSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)

        try:
            add_order_items(
                order=order,
                items=serializer.validated_data["items"],
                changed_by=request.user,
                reason=serializer.validated_data["reason"],
            )
        except ValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.refresh_from_db()

        return Response(
            OrderDetailSerializer(order).data,
            status=status.HTTP_200_OK,
        )
