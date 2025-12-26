import os
import stripe
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

PRICE_BASIC = os.getenv("STRIPE_PRICE_BASIC")
PRICE_PRO = os.getenv("STRIPE_PRICE_PRO")

SUCCESS_URL = os.getenv("FRONTEND_SUCCESS_URL", "http://localhost:3000/dashboard?success=1")
CANCEL_URL = os.getenv("FRONTEND_CANCEL_URL", "http://localhost:3000/dashboard?canceled=1")

PLAN_TO_PRICE = {
    "basic": PRICE_BASIC,
    "pro": PRICE_PRO,
}

def format_user_billing_payload(user):
    return {
        "subscription_status": user.subscription_status,
        "current_plan": user.current_plan,
        "total_amount_paid_cents": int(user.total_amount_paid),
    }

def ensure_stripe_customer(user):
    if user.stripe_customer_id:
        return user.stripe_customer_id

    customer = stripe.Customer.create(
        email=user.email or None,
        name=user.get_full_name() or user.username,
        metadata={"django_user_id": str(user.id)},
    )
    user.stripe_customer_id = customer["id"]
    user.save(update_fields=["stripe_customer_id"])
    return user.stripe_customer_id

class BillingStatusView(APIView):
    def get(self, request):
        return Response(format_user_billing_payload(request.user))

class ChangePlanView(APIView):
    """
    POST { "plan": "basic" | "pro" | "none" }

    - If user has no active subscription and chooses basic/pro -> creates Checkout Session to start subscription
    - If user has an active subscription -> updates Stripe subscription price (upgrade/downgrade)
    - If plan=none -> cancels subscription (immediately by default here)
    """
    def post(self, request):
        plan = (request.data.get("plan") or "").lower().strip()
        if plan not in ["basic", "pro", "none"]:
            return Response({"error": "plan must be one of: basic, pro, none"}, status=400)

        user = request.user
        customer_id = ensure_stripe_customer(user)

        # Cancel
        if plan == "none":
            if user.stripe_subscription_id:
                try:
                    stripe.Subscription.cancel(user.stripe_subscription_id)
                except stripe.error.InvalidRequestError:
                    pass  # subscription may already be canceled/deleted

            # Let webhook be source of truth; but also update quickly
            user.subscription_status = "inactive"
            user.current_plan = "none"
            user.stripe_subscription_id = None
            user.save(update_fields=["subscription_status", "current_plan", "stripe_subscription_id"])

            return Response({"ok": True, "action": "canceled", "user": format_user_billing_payload(user)})

        # basic/pro
        price_id = PLAN_TO_PRICE.get(plan)
        if not price_id:
            return Response({"error": "Stripe price id missing. Set STRIPE_PRICE_BASIC / STRIPE_PRICE_PRO"}, status=500)

        # If no subscription yet: create Checkout Session (collect payment method + start subscription)
        if not user.stripe_subscription_id:
            session = stripe.checkout.Session.create(
                mode="subscription",
                customer=customer_id,
                line_items=[{"price": price_id, "quantity": 1}],
                success_url=SUCCESS_URL,
                cancel_url=CANCEL_URL,
                metadata={"django_user_id": str(user.id), "target_plan": plan},
            )
            return Response({"ok": True, "action": "checkout", "checkout_url": session["url"]})

        # If subscription exists: modify it (upgrade/downgrade)
        try:
            sub = stripe.Subscription.retrieve(user.stripe_subscription_id, expand=["items"])
            items = sub["items"]["data"]
            if not items:
                # fallback: create new checkout session
                session = stripe.checkout.Session.create(
                    mode="subscription",
                    customer=customer_id,
                    line_items=[{"price": price_id, "quantity": 1}],
                    success_url=SUCCESS_URL,
                    cancel_url=CANCEL_URL,
                    metadata={"django_user_id": str(user.id), "target_plan": plan},
                )
                return Response({"ok": True, "action": "checkout", "checkout_url": session["url"]})

            item_id = items[0]["id"]

            updated = stripe.Subscription.modify(
                user.stripe_subscription_id,
                items=[{"id": item_id, "price": price_id}],
                proration_behavior="create_prorations",
            )

            # Quick UI response (webhook will finalize truth)
            user.current_plan = plan
            user.subscription_status = "active"
            user.save(update_fields=["current_plan", "subscription_status"])

            return Response({"ok": True, "action": "updated", "user": format_user_billing_payload(user)})
        except stripe.error.InvalidRequestError:
            # Subscription invalid -> create checkout
            user.stripe_subscription_id = None
            user.save(update_fields=["stripe_subscription_id"])
            session = stripe.checkout.Session.create(
                mode="subscription",
                customer=customer_id,
                line_items=[{"price": price_id, "quantity": 1}],
                success_url=SUCCESS_URL,
                cancel_url=CANCEL_URL,
                metadata={"django_user_id": str(user.id), "target_plan": plan},
            )
            return Response({"ok": True, "action": "checkout", "checkout_url": session["url"]})
