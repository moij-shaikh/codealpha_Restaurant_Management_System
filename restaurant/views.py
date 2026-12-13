from decimal import Decimal

from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import (
    Inventory,
    MenuItem,
    Order,
    OrderItem,
    Reservation,
    Table,
)
from .serializers import (
    InventorySerializer,
    MenuItemSerializer,
    OrderCreateSerializer,
    OrderSerializer,
    ReservationSerializer,
    TableSerializer,
)


@extend_schema(methods=["POST"], request=MenuItemSerializer)
@api_view(["GET", "POST"])
def menu_list(request):
    if request.method == "GET":
        menu_items = MenuItem.objects.all()

        serializer = MenuItemSerializer(menu_items, many=True)

        return Response(serializer.data)
    elif request.method == "POST":
        serializer = MenuItemSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(methods=["POST"], request=TableSerializer)
@api_view(["GET", "POST"])
def table_list(request):
    if request.method == "GET":
        tables = Table.objects.all()

        serializer = TableSerializer(tables, many=True)

        return Response(serializer.data)
    elif request.method == "POST":
        serializer = TableSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(methods=["POST"], request=ReservationSerializer)
@api_view(["GET", "POST"])
def reservation_list(request):
    if request.method == "GET":
        reservations = Reservation.objects.all()

        serializer = ReservationSerializer(reservations, many=True)

        return Response(serializer.data)
    elif request.method == "POST":
        serializer = ReservationSerializer(data=request.data)

        if serializer.is_valid():
            table = serializer.validated_data["table"]
            date = serializer.validated_data["date"]
            existing_reservation = Reservation.objects.filter(
                table=table, date=date
            ).exists()
            if existing_reservation:
                return Response(
                    {"error": "This table is already reserved on this date."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    methods=["POST"], request=OrderCreateSerializer, responses={201: OrderSerializer}
)
@api_view(["GET", "POST"])
def order_list(request):

    if request.method == "GET":
        orders = Order.objects.all()
        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data)

    elif request.method == "POST":
        serializer = OrderCreateSerializer(data=request.data)

        if serializer.is_valid():
            table_id = serializer.validated_data["table"]
            items = serializer.validated_data["items"]

            table = Table.objects.filter(id=table_id).first()

            if table is None:
                return Response(
                    {"error": "Table does not exist."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            total_amount = Decimal("0.00")
            order_items = []
            inventory_deductions = {}

            for item in items:
                menu_item_id = item["menu_item"]
                quantity = item["quantity"]

                menu_item = MenuItem.objects.filter(
                    id=menu_item_id, is_available=True
                ).first()

                if menu_item is None:
                    return Response(
                        {"error": "Menu item does not exist or is unavailable."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                inventory = Inventory.objects.filter(menu_item=menu_item).first()

                if inventory is None:
                    return Response(
                        {"error": f"Inventory not found for {menu_item.name}."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                total_amount = total_amount + (menu_item.price * quantity)

                order_items.append({"menu_item": menu_item, "quantity": quantity})

                if inventory.id in inventory_deductions:
                    inventory_deductions[inventory.id]["quantity"] += quantity

                else:
                    inventory_deductions[inventory.id] = {
                        "inventory": inventory,
                        "quantity": quantity,
                    }

            for deduction in inventory_deductions.values():
                inventory = deduction["inventory"]
                required_quantity = deduction["quantity"]

                if inventory.quantity < required_quantity:
                    return Response(
                        {"error": f"Not enough {inventory.menu_item.name} in stock."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            with transaction.atomic():
                order = Order.objects.create(table=table, total_amount=total_amount)

                for item in order_items:
                    OrderItem.objects.create(
                        order=order,
                        menu_item=item["menu_item"],
                        quantity=item["quantity"],
                    )

                for deduction in inventory_deductions.values():
                    inventory = deduction["inventory"]
                    required_quantity = deduction["quantity"]

                    inventory.quantity = inventory.quantity - required_quantity
                    inventory.save()

            response_serializer = OrderSerializer(order)

            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(methods=["POST"], request=InventorySerializer)
@api_view(["GET", "POST"])
def inventory_list(request):
    if request.method == "GET":
        inventory = Inventory.objects.all()
        serializer = InventorySerializer(inventory, many=True)
        return Response(serializer.data)
    elif request.method == "POST":
        serializer = InventorySerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(methods=["PATCH"], request=InventorySerializer)
@api_view(["PATCH"])
def inventory_detail(request, id):
    inventory = Inventory.objects.filter(id=id).first()
    if inventory is None:
        return Response(
            {"error": "Inventory item not found."}, status=status.HTTP_404_NOT_FOUND
        )
    serializer = InventorySerializer(inventory, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
