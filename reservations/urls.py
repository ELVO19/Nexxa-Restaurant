from django.urls import path
from . import views

urlpatterns = [
    path("", views.reservation_list, name="reservation_list"),
    path("new/", views.reservation_create, name="reservation_create"),
    path("<int:pk>/", views.reservation_detail, name="reservation_detail"),
    path("<int:pk>/edit/", views.reservation_edit, name="reservation_edit"),

    path('api/booking/',   views.make_reservation_api, name='make_reservation_api'),
]
