from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ('id','customer_name','table_number','total','status','created_at')
    list_filter   = ('status',)
    list_editable = ('status',)
    search_fields = ('customer_name','table_number')
    ordering      = ('-created_at',)

