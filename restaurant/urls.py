from django.urls import path

from . import views

urlpatterns = [
    path("menu/", views.menu_list),
    path("tables/", views.table_list),
    path("reservations/", views.reservation_list),
    path('orders/', views.order_list),
    path('inventory/', views.inventory_list),

    path('inventory/<int:id>/', views.inventory_detail),
]
