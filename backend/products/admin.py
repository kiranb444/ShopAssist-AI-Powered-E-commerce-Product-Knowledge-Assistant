from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "brand", "category", "price", "rating", "review_count")
    list_filter = ("category", "brand")
    search_fields = ("name", "brand", "warranty")
