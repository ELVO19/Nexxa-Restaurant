import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from .models import Order, OrderItem
from menu.models import MenuItem
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST



def order_list(request):
    status_filter = request.GET.get("status", "")
    orders = Order.objects.prefetch_related("items__menu_item").all()
    if status_filter:
        orders = orders.filter(status=status_filter)
    status_choices = Order.STATUS_CHOICES
    return render(request, "orders/order_list.html", {
        "orders": orders,
        "status_choices": status_choices,
        "current_status": status_filter,
    })


def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items__menu_item"), pk=pk)
    return render(request, "orders/order_detail.html", {"order": order})


def order_create(request):
    menu_items = MenuItem.objects.filter(is_available=True).select_related("category")
    if request.method == "POST":
        order = Order.objects.create(
            table_number=request.POST.get("table_number") or None,
            order_type=request.POST.get("order_type", "dine_in"),
            customer_name=request.POST.get("customer_name", ""),
            customer_notes=request.POST.get("customer_notes", ""),
        )
        item_ids = request.POST.getlist("item_ids")
        quantities = request.POST.getlist("quantities")
        for item_id, qty in zip(item_ids, quantities):
            qty = int(qty)
            if qty > 0:
                menu_item = MenuItem.objects.get(pk=item_id)
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=qty,
                    unit_price=menu_item.price,
                )
        messages.success(request, f"Order #{order.pk} created successfully.")
        return redirect("order_detail", pk=order.pk)
    return render(request, "orders/order_create.html", {"menu_items": menu_items})


def order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f"Order #{order.pk} status updated to {order.get_status_display()}.")
    return redirect("order_detail", pk=pk)

def place_order(request):
    try:
        data = json.loads(request.body)
        name  = data.get('customer_name','').strip()
        items = data.get('items', [])
        if not name:  return JsonResponse({'success':False,'error':'Name required'},status=400)
        if not items: return JsonResponse({'success':False,'error':'No items'},status=400)
        order = Order.objects.create(
            customer_name = name,
            table_number  = data.get('table_number','Takeaway'),
            items         = items,
            notes         = data.get('notes',''),
            total         = data.get('total', 0),
        )
        return JsonResponse({'success': True, 'order_id': order.id})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
@require_POST
def place_order_api(request):

    try:
        data = json.loads(request.body)

        customer_name = data.get('customer_name', '').strip()
        table_number  = data.get('table_number', 'Takeaway').strip()
        order_type    = data.get('order_type', 'dine_in')
        notes         = data.get('notes', '')
        items         = data.get('items', [])   # [{menu_item_id, quantity, unit_price, notes}]

        if not customer_name:
            return JsonResponse({'success': False, 'error': 'Customer name is required'}, status=400)
        if not items:
            return JsonResponse({'success': False, 'error': 'No items in order'}, status=400)

        # Create the Order
        order = Order.objects.create(
            customer_name = customer_name,
            table_number  = table_number,
            order_type    = order_type,
            notes         = notes,
            status        = 'pending',
            total         = 0,
        )

        total = 0
        for item in items:
            menu_item_id = item.get('menu_item_id')
            quantity     = int(item.get('quantity', 1))
            unit_price   = float(item.get('unit_price', 0))
            item_notes   = item.get('notes', '')

            try:
                menu_item = MenuItem.objects.get(pk=menu_item_id)
            except MenuItem.DoesNotExist:
                order.delete()
                return JsonResponse({'success': False, 'error': f'Menu item {menu_item_id} not found'}, status=400)

            OrderItem.objects.create(
                order      = order,
                menu_item  = menu_item,
                quantity   = quantity,
                unit_price = unit_price,
                notes      = item_notes,
            )
            total += unit_price * quantity

        # Save the calculated total
        order.total = total
        order.save()

        return JsonResponse({'success': True, 'order_id': order.pk})

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)