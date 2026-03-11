from django.contrib import admin
from .models import StaffMember, Role, Shift


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(StaffMember)
class StaffAdmin(admin.ModelAdmin):
    list_display  = ('full_name', 'role', 'order', 'is_active', 'status', 'hire_date')
    list_editable = ('order','is_active')
    search_fields = ('first_name','last_name','role__name')
    list_filter   = ('status','role')


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ('staff_member', 'date', 'start_time', 'end_time')
    list_filter = ('date',)