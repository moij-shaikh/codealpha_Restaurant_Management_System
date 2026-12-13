from django.shortcuts import render
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import MenuItem, Reservation, Table
from .serializers import MenuItemSerializer, ReservationSerializer, TableSerializer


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
