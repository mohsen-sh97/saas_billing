from django.urls import path
from .views import BillingStatusView, ChangePlanView

urlpatterns = [
    path("status/", BillingStatusView.as_view(), name="billing-status"),
    path("change-plan/", ChangePlanView.as_view(), name="billing-change-plan"),
]
