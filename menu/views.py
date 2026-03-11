from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Category, MenuItem


def index(request):
    return render(request, 'menu/index.html')


def menu_list(request):
    categories = Category.objects.prefetch_related("items").all()
    featured   = MenuItem.objects.filter(is_featured=True, is_available=True)[:6]
    return render(request, "menu/menu_list.html", {
        "categories": categories,
        "featured":   featured,
    })


def menu_detail(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    return render(request, "menu/menu_detail.html", {"item": item})


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    items    = category.items.filter(is_available=True)
    return render(request, "menu/category_detail.html", {
        "category": category,
        "items":    items,
    })


def menu_api(request):

    try:
        items = MenuItem.objects.filter(is_available=True).select_related('category').order_by('category__order', 'name')
        data  = []
        for item in items:
            data.append({
                'id':           item.pk,
                'name':         item.name,
                'description':  item.description,        # real field
                'price':        float(item.price),
                'category':     item.category.name if item.category else 'Other',
                'category_icon': item.category.icon if item.category else '',
                'is_vegetarian': item.is_vegetarian,
                'is_vegan':      item.is_vegan,
                'is_gluten_free': item.is_gluten_free,
                'is_featured':   item.is_featured,
            })
        return JsonResponse({'items': data})
    except Exception as e:
        return JsonResponse({'items': [], 'error': str(e)}, status=500)
