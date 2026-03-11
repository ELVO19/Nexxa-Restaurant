import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Reservation


def reservation_list(request):
    status_filter = request.GET.get("status", "")
    date_filter = request.GET.get("date", "")
    reservations = Reservation.objects.all()
    if status_filter:
        reservations = reservations.filter(status=status_filter)
    if date_filter:
        reservations = reservations.filter(date=date_filter)
    return render(request, "reservations/reservation_list.html", {
        "reservations": reservations,
        "status_choices": Reservation.STATUS_CHOICES,
        "current_status": status_filter,
        "current_date": date_filter,
    })


def reservation_detail(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    return render(request, "reservations/reservation_detail.html", {"reservation": reservation})


def reservation_create(request):
    if request.method == "POST":
        reservation = Reservation.objects.create(
            customer_name=request.POST["customer_name"],
            customer_email=request.POST["customer_email"],
            customer_phone=request.POST["customer_phone"],
            party_size=request.POST["party_size"],
            date=request.POST["date"],
            time=request.POST["time"],
            special_requests=request.POST.get("special_requests", ""),
        )
        messages.success(request, f"Reservation for {reservation.customer_name} created.")
        return redirect("reservation_detail", pk=reservation.pk)
    return render(request, "reservations/reservation_form.html", {"action": "Create"})


def reservation_edit(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    if request.method == "POST":
        reservation.customer_name = request.POST["customer_name"]
        reservation.customer_email = request.POST["customer_email"]
        reservation.customer_phone = request.POST["customer_phone"]
        reservation.party_size = request.POST["party_size"]
        reservation.date = request.POST["date"]
        reservation.time = request.POST["time"]
        reservation.status = request.POST.get("status", reservation.status)
        reservation.table_number = request.POST.get("table_number") or None
        reservation.special_requests = request.POST.get("special_requests", "")
        reservation.save()
        messages.success(request, "Reservation updated.")
        return redirect("reservation_detail", pk=pk)
    return render(request, "reservations/reservation_form.html", {
        "reservation": reservation,
        "action": "Edit",
        "status_choices": Reservation.STATUS_CHOICES,
    })

@csrf_exempt
@require_POST
def make_reservation_api(request):

    try:
        data = json.loads(request.body)

        # Match your exact Reservation model fields
        customer_name  = data.get('customer_name', '').strip()
        customer_email = data.get('customer_email', '').strip()
        customer_phone = data.get('customer_phone', '').strip()
        party_size     = data.get('party_size', 1)
        date           = data.get('date', '')         # "2025-12-25"
        time           = data.get('time', '')         # "19:00"
        special_requests = data.get('special_requests', '')

        if not customer_name:
            return JsonResponse({'success': False, 'error': 'Name is required'}, status=400)
        if not customer_email:
            return JsonResponse({'success': False, 'error': 'Email is required'}, status=400)
        if not date or not time:
            return JsonResponse({'success': False, 'error': 'Date and time are required'}, status=400)

        reservation = Reservation.objects.create(
            customer_name    = customer_name,
            customer_email   = customer_email,
            customer_phone   = customer_phone,
            party_size       = int(party_size),
            date             = date,
            time             = time + ':00',    # "19:00" → "19:00:00"
            status           = 'pending',       # admin can then confirm it
            special_requests = special_requests,
        )

        return JsonResponse({'success': True, 'reservation_id': reservation.pk})

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)