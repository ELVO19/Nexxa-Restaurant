from django.urls import path
from . import views

urlpatterns = [
    path('',views.index,name='index'),
    path('list/',views.menu_list,name='menu_list'),
    path('item/<int:pk>/',views.menu_detail,name='menu_detail'),
    path('category/<int:pk>/',views.category_detail,name='category_detail'),

    path('api/menu/', views.menu_api,name='menu_api'),
]
