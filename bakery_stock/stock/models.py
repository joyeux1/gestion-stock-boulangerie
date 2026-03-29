from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Supplier(TimestampedModel):
    name = models.CharField(max_length=120)
    contact_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    quality_score = models.PositiveSmallIntegerField(default=80)

    def __str__(self) -> str:
        return self.name


class Ingredient(TimestampedModel):
    name = models.CharField(max_length=120)
    sku = models.CharField(max_length=50, unique=True)
    unit = models.CharField(max_length=20, default="kg")
    reorder_level = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("5"))
    current_stock = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    average_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))

    def __str__(self) -> str:
        return f"{self.name} ({self.sku})"


class PurchaseOrder(TimestampedModel):
    STATUS_CHOICES = [
        ("draft", "Brouillon"),
        ("ordered", "Commandé"),
        ("received", "Reçu"),
        ("canceled", "Annulé"),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchase_orders")
    reference = models.CharField(max_length=80, unique=True)
    expected_delivery = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")

    @property
    def total_amount(self) -> Decimal:
        return sum((line.total_price for line in self.lines.all()), Decimal("0"))

    def __str__(self) -> str:
        return self.reference


class PurchaseOrderLine(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="lines")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def total_price(self) -> Decimal:
        return self.quantity * self.unit_price


class Product(TimestampedModel):
    name = models.CharField(max_length=120)
    sku = models.CharField(max_length=50, unique=True)
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)
    current_stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class ProductRecipe(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="recipe_lines")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantity_per_unit = models.DecimalField(max_digits=8, decimal_places=3)

    class Meta:
        unique_together = ("product", "ingredient")


class InventoryMovement(TimestampedModel):
    MOVEMENT_TYPES = [
        ("purchase", "Achat"),
        ("production", "Production"),
        ("sale", "Vente"),
        ("adjustment", "Ajustement"),
        ("waste", "Perte"),
    ]

    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name="movements", null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements", null=True, blank=True)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.CharField(max_length=255, blank=True)


class Sale(TimestampedModel):
    payment_mode = models.CharField(max_length=30, default="cash")
    sold_at = models.DateTimeField(default=timezone.now)

    @property
    def total_amount(self) -> Decimal:
        return sum((line.total_price for line in self.lines.all()), Decimal("0"))


class SaleLine(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def total_price(self) -> Decimal:
        return self.unit_price * self.quantity


class MarketingCampaign(TimestampedModel):
    CHANNEL_CHOICES = [
        ("sms", "SMS"),
        ("email", "Email"),
        ("social", "Réseaux sociaux"),
        ("in_store", "En magasin"),
    ]

    name = models.CharField(max_length=120)
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    conversions = models.PositiveIntegerField(default=0)
    revenue_generated = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))

    @property
    def roi(self) -> Decimal:
        if self.budget == 0:
            return Decimal("0")
        return ((self.revenue_generated - self.budget) / self.budget) * Decimal("100")
