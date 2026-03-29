from django import forms

from .models import MarketingCampaign, Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "sku", "sale_price", "current_stock", "is_active"]


class MarketingCampaignForm(forms.ModelForm):
    class Meta:
        model = MarketingCampaign
        fields = [
            "name",
            "channel",
            "start_date",
            "end_date",
            "budget",
            "conversions",
            "revenue_generated",
        ]
