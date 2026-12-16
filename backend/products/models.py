from django.db import models


class Product(models.Model):
    CATEGORY_ELECTRONICS = "Electronics"
    CATEGORY_ACCESSORIES = "Accessories"
    CATEGORY_HOME = "Home & Living"

    CATEGORY_CHOICES = [
        (CATEGORY_ELECTRONICS, "Electronics"),
        (CATEGORY_ACCESSORIES, "Accessories"),
        (CATEGORY_HOME, "Home & Living"),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    brand = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    review_count = models.IntegerField(default=0)
    warranty = models.CharField(max_length=200)
    short_description = models.TextField(blank=True)
    image_url = models.CharField(max_length=300)
    pdf_file = models.CharField(max_length=300)
    keywords = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.name} ({self.brand})"

    @property
    def pdf_url(self):
        return f"/media/{self.pdf_file}"
