from django.db import models

class ProcessedStripeInvoice(models.Model):
    """
    Prevent double-increment of total_amount_paid if Stripe retries webhooks.
    """
    invoice_id = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_id
