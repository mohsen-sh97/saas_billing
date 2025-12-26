from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Billing", {"fields": ("subscription_status", "current_plan", "total_amount_paid", "stripe_customer_id", "stripe_subscription_id")}),
    )
