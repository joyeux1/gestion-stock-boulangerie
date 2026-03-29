import json

from django.http import HttpRequest, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import MarketingCampaignForm, ProductForm
from .models import Ingredient, MarketingCampaign, Product, Sale
from .services import dashboard_metrics, record_sale


def dashboard(request: HttpRequest):
    return render(
        request,
        "stock/dashboard.html",
        {
            "products": Product.objects.all().order_by("name"),
            "ingredients": Ingredient.objects.all().order_by("name"),
            "campaigns": MarketingCampaign.objects.all().order_by("-created_at")[:5],
            "latest_sales": Sale.objects.all().order_by("-sold_at")[:10],
            "product_form": ProductForm(),
            "campaign_form": MarketingCampaignForm(),
        },
    )


def metrics_api(request: HttpRequest):
    return JsonResponse(dashboard_metrics())


@require_http_methods(["POST"])
def create_product(request: HttpRequest):
    form = ProductForm(request.POST)
    if form.is_valid():
        form.save()
    return redirect("stock:dashboard")


@require_http_methods(["POST"])
def create_campaign(request: HttpRequest):
    form = MarketingCampaignForm(request.POST)
    if form.is_valid():
        form.save()
    return redirect("stock:dashboard")


@require_http_methods(["POST"])
def create_sale_api(request: HttpRequest):
    try:
        payload = json.loads(request.body.decode("utf-8"))
        sale = record_sale(payload)
        return JsonResponse({"id": sale.id, "total": float(sale.total_amount)}, status=201)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    except Exception as exc:
        return JsonResponse({"error": f"Erreur inattendue: {exc}"}, status=500)
