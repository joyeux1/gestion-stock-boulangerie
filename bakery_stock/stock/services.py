from decimal import Decimal

from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from .models import Ingredient, InventoryMovement, MarketingCampaign, Product, Sale, SaleLine


@transaction.atomic
def record_sale(payload: dict) -> Sale:
    sale = Sale.objects.create(payment_mode=payload.get("payment_mode", "cash"), sold_at=timezone.now())
    for line in payload["lines"]:
        product = Product.objects.select_for_update().get(pk=line["product_id"])
        quantity = int(line["quantity"])
        if product.current_stock < quantity:
            raise ValueError(f"Stock insuffisant pour {product.name}")

        SaleLine.objects.create(
            sale=sale,
            product=product,
            quantity=quantity,
            unit_price=product.sale_price,
        )
        product.current_stock -= quantity
        product.save(update_fields=["current_stock", "updated_at"])

        InventoryMovement.objects.create(
            product=product,
            movement_type="sale",
            quantity=Decimal(str(quantity)),
            note=f"Vente #{sale.pk}",
        )
    return sale


def low_stock_ingredients() -> list[Ingredient]:
    return list(Ingredient.objects.filter(current_stock__lte=F("reorder_level")))


def dashboard_metrics() -> dict:
    today = timezone.now().date()
    sales_today = Sale.objects.filter(sold_at__date=today)
    revenue_today = sum((sale.total_amount for sale in sales_today), Decimal("0"))
    campaign_stats = MarketingCampaign.objects.aggregate(
        total_budget=Sum("budget"),
        total_revenue=Sum("revenue_generated"),
        total_conversions=Sum("conversions"),
    )

    return {
        "revenue_today": float(revenue_today),
        "tickets_today": sales_today.count(),
        "active_products": Product.objects.filter(is_active=True).count(),
        "campaigns": {
            "budget": float(campaign_stats["total_budget"] or 0),
            "revenue": float(campaign_stats["total_revenue"] or 0),
            "conversions": int(campaign_stats["total_conversions"] or 0),
        },
    }
