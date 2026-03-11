from django.urls import path
from . import views

urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("new/", views.order_create, name="order_create"),
    path("<int:pk>/", views.order_detail, name="order_detail"),
    path("<int:pk>/status/", views.order_update_status, name="order_update_status"),
    path('order/', views.place_order, name='place_order'),

    path('api/order/',    views.place_order_api, name='place_order_api'),
]
