from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="products-index"),
    path("api/", views.api_list_products, name="products-api"),
    path("api/naive/", views.api_list_products_naive, name="products-api-naive"),
]
