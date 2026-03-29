from django.urls import path

from . import views

app_name = "stock"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("products/create/", views.create_product, name="create_product"),
    path("campaigns/create/", views.create_campaign, name="create_campaign"),
    path("api/metrics/", views.metrics_api, name="metrics_api"),
    path("api/sales/", views.create_sale_api, name="create_sale_api"),
]
