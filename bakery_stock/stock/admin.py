from django.contrib import admin

from .models import (
    Ingredient,
    InventoryMovement,
    MarketingCampaign,
    Product,
    ProductRecipe,
    PurchaseOrder,
    PurchaseOrderLine,
    Sale,
    SaleLine,
    Supplier,
)

admin.site.register(Supplier)
admin.site.register(Ingredient)
admin.site.register(PurchaseOrder)
admin.site.register(PurchaseOrderLine)
admin.site.register(Product)
admin.site.register(ProductRecipe)
admin.site.register(InventoryMovement)
admin.site.register(Sale)
admin.site.register(SaleLine)
admin.site.register(MarketingCampaign)
