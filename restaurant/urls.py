from django.urls import path

from . import views

urlpatterns = [
    path("menu/", views.menu_list),
    path("tables/", views.table_list),
    path("reservations/", views.reservation_list),
]
