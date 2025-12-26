from django.contrib import admin
from django.urls import path, include
from billing.stripe_webhook import stripe_webhook
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),

    # JWT for Next.js
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Billing API
    path("api/billing/", include("billing.urls")),

    # Stripe webhook (public)
    path("api/stripe/webhook/", stripe_webhook, name="stripe-webhook"),
]
