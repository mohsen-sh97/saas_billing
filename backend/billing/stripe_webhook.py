import os
import stripe
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from accounts.models import User
from .models import ProcessedStripeInvoice

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

PRICE_BASIC = os.getenv("STRIPE_PRICE_BASIC")
PRICE_PRO = os.getenv("STRIPE_PRICE_PRO")

def plan_from_subscription(subscription_obj) -> str:
    """
    Decide current plan by price id.
    """
    try:
        items = subscription_obj["items"]["data"]
        if not items:
            return "none"
        price_id = items[0]["price"]["id"]
        if price_id == PRICE_BASIC:
            return "basic"
        if price_id == PRICE_PRO:
            return "pro"
        return "none"
    except Exception:
        return "none"

def status_from_subscription(subscription_obj) -> str:
    # Stripe statuses: active, trialing, past_due, canceled, unpaid, incomplete...
    s = (subscription_obj.get("status") or "").lower()
    return "active" if s in ["active", "trialing"] else "inactive"

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")

    if not WEBHOOK_SECRET:
        return HttpResponseBadRequest("Missing STRIPE_WEBHOOK_SECRET")

    try:
        event = stripe.Webhook.construct_event(payload=payload, sig_header=sig_header, secret=WEBHOOK_SECRET)
    except ValueError as e:
        print("Webhook ValueError failed:", str(e))
        return HttpResponseBadRequest("Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        print("Webhook signature verification failed:", str(e))
        return HttpResponseBadRequest("Invalid signature")

    print("Stripe event received:", event["type"])
    event_type = event["type"]
    data_object = event["data"]["object"]

    # 1) Keep subscription_status and current_plan in sync
    if event_type in ["customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"]:
        subscription = data_object
        customer_id = subscription.get("customer")
        if customer_id:
            user = User.objects.filter(stripe_customer_id=customer_id).first()
            if user:
                new_status = status_from_subscription(subscription)
                new_plan = plan_from_subscription(subscription) if new_status == "active" else "none"

                user.subscription_status = new_status
                user.current_plan = new_plan

                # Keep latest subscription id when active
                if new_status == "active":
                    user.stripe_subscription_id = subscription.get("id")
                else:
                    user.stripe_subscription_id = None

                user.save(update_fields=["subscription_status", "current_plan", "stripe_subscription_id"])

    # 2) Increment Lifetime Value (total_amount_paid) — in cents
    # Use invoice.payment_succeeded (recommended for subscription payments)
    if event_type == "invoice.payment_succeeded":
        invoice = data_object
        invoice_id = invoice.get("id")
        customer_id = invoice.get("customer")
        amount_paid = int(invoice.get("amount_paid") or 0)  # cents

        if invoice_id and customer_id and amount_paid > 0:
            user = User.objects.filter(stripe_customer_id=customer_id).first()
            if user:
                # Idempotency: only count each invoice once
                with transaction.atomic():
                    already = ProcessedStripeInvoice.objects.select_for_update().filter(invoice_id=invoice_id).exists()
                    if not already:
                        ProcessedStripeInvoice.objects.create(invoice_id=invoice_id)

                        u = User.objects.select_for_update().get(id=user.id)
                        u.total_amount_paid = int(u.total_amount_paid) + amount_paid
                        u.save(update_fields=["total_amount_paid"])

    return JsonResponse({"received": True})
