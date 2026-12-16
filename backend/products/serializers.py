from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    pdf_url = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "brand",
            "category",
            "price",
            "rating",
            "review_count",
            "warranty",
            "short_description",
            "image_url",
            "pdf_file",
            "pdf_url",
        ]
