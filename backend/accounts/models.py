from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class SubscriptionStatus(models.TextChoices):
        ACTIVE = "active"
        INACTIVE = "inactive"

    class CurrentPlan(models.TextChoices):
        NONE = "none"
        BASIC = "basic"
        PRO = "pro"

    subscription_status = models.CharField(
        max_length=16, choices=SubscriptionStatus.choices, default=SubscriptionStatus.INACTIVE
    )
    current_plan = models.CharField(
        max_length=16, choices=CurrentPlan.choices, default=CurrentPlan.NONE
    )

    # LIFETIME VALUE in CENTS (integer)
    total_amount_paid = models.BigIntegerField(default=0)

    # Stripe linkage
    stripe_customer_id = models.CharField(max_length=128, blank=True, null=True, db_index=True)
    stripe_subscription_id = models.CharField(max_length=128, blank=True, null=True, db_index=True)

    def __str__(self):
        return f"{self.username} ({self.current_plan}, {self.subscription_status})"
