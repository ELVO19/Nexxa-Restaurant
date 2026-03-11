from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import StaffMember, Role, Shift


def staff_list(request):
    status_filter = request.GET.get("status", "")
    members = StaffMember.objects.select_related("role").all()
    if status_filter:
        members = members.filter(status=status_filter)
    roles = Role.objects.all()
    return render(request, "staff/staff_list.html", {
        "members": members,
        "roles": roles,
        "status_choices": StaffMember.STATUS_CHOICES,
        "current_status": status_filter,
    })


def staff_detail(request, pk):
    member = get_object_or_404(StaffMember.objects.select_related("role"), pk=pk)
    shifts = member.shifts.order_by("-date")[:10]
    return render(request, "staff/staff_detail.html", {
        "member": member,
        "shifts": shifts,
    })


def staff_create(request):
    roles = Role.objects.all()
    if request.method == "POST":
        member = StaffMember.objects.create(
            first_name=request.POST["first_name"],
            last_name=request.POST["last_name"],
            email=request.POST["email"],
            phone=request.POST.get("phone", ""),
            role_id=request.POST.get("role") or None,
            status=request.POST.get("status", "active"),
            hire_date=request.POST["hire_date"],
            hourly_rate=request.POST.get("hourly_rate") or None,
            notes=request.POST.get("notes", ""),
        )
        messages.success(request, f"{member.full_name} added to staff.")
        return redirect("staff_detail", pk=member.pk)
    return render(request, "staff/staff_form.html", {"roles": roles, "action": "Add"})


def staff_edit(request, pk):
    member = get_object_or_404(StaffMember, pk=pk)
    roles = Role.objects.all()
    if request.method == "POST":
        member.first_name = request.POST["first_name"]
        member.last_name = request.POST["last_name"]
        member.email = request.POST["email"]
        member.phone = request.POST.get("phone", "")
        member.role_id = request.POST.get("role") or None
        member.status = request.POST.get("status", member.status)
        member.hire_date = request.POST["hire_date"]
        member.hourly_rate = request.POST.get("hourly_rate") or None
        member.notes = request.POST.get("notes", "")
        member.save()
        messages.success(request, f"{member.full_name} updated.")
        return redirect("staff_detail", pk=pk)
    return render(request, "staff/staff_form.html", {
        "member": member,
        "roles": roles,
        "action": "Edit",
        "status_choices": StaffMember.STATUS_CHOICES,
    })

