import re
from decimal import Decimal, InvalidOperation
from django.db.models import Q
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Product
from .serializers import ProductSerializer


PRICE_BUCKETS = [
    ("0-50", "$0 - $50", Decimal("0"), Decimal("50")),
    ("50-100", "$50 - $100", Decimal("50"), Decimal("100")),
    ("100-200", "$100 - $200", Decimal("100"), Decimal("200")),
    ("200+", "$200+", Decimal("200"), None),
]


def _parse_multi_param(request, name: str) -> list[str]:
    values = []
    for raw in request.query_params.getlist(name):
        for part in raw.split(","):
            part = part.strip()
            if part:
                values.append(part)
    return values


def _apply_search(queryset, search: str):
    if not search:
        return queryset
    tokens = re.findall(r"[a-z0-9]+", search.lower())
    if not tokens:
        return queryset.none()
    normalized = "".join(tokens)

    matching_ids = []
    for prod in queryset:
        haystack = " ".join(
            [prod.name, prod.brand, prod.category, prod.short_description, prod.keywords]
        ).lower()
        alpha_words = re.findall(r"[a-z0-9]+", haystack)
        raw_words = [
            w.strip(".,!?;:\"'()[]{}")
            for w in haystack.split()
            if w.strip(".,!?;:\"'()[]{}")
        ]
        word_starts = set(alpha_words + raw_words)
        joined_words = [
            alpha_words[i] + alpha_words[i + 1]
            for i in range(len(alpha_words) - 1)
        ]
        compound_candidates = word_starts | set(joined_words)

        token_match = all(any(w.startswith(t) for w in word_starts) for t in tokens)
        compound_match = bool(normalized) and any(
            c.startswith(normalized) for c in compound_candidates
        )
        if token_match or compound_match:
            matching_ids.append(prod.id)
    return queryset.filter(id__in=matching_ids)


def _parse_finite_decimal(raw_value: str) -> Decimal | None:
    if not raw_value:
        return None
    try:
        val = Decimal(raw_value)
    except InvalidOperation:
        return None
    if not val.is_finite():
        return None
    return val


def _apply_price_filters(queryset, price_ranges: list[str], min_price: str, max_price: str):
    min_val = _parse_finite_decimal(min_price)
    if min_val is not None:
        queryset = queryset.filter(price__gte=min_val)
    max_val = _parse_finite_decimal(max_price)
    if max_val is not None:
        queryset = queryset.filter(price__lte=max_val)

    if price_ranges:
        bucket_q = Q()
        bucket_map = {key: (low, high) for key, _, low, high in PRICE_BUCKETS}
        matched_any = False
        for key in price_ranges:
            if key in bucket_map:
                matched_any = True
                low, high = bucket_map[key]
                if high is None:
                    bucket_q |= Q(price__gte=low)
                elif low == Decimal("0"):
                    bucket_q |= Q(price__gte=low, price__lt=high)
                else:
                    bucket_q |= Q(price__gte=low, price__lt=high)
        if matched_any:
            queryset = queryset.filter(bucket_q)
    return queryset


class ProductListAPIView(APIView):
    """GET /api/products/ with search, category, brand, and price range filters."""

    def get(self, request):
        search = (request.query_params.get("search") or "").strip()
        categories = _parse_multi_param(request, "category")
        brands = _parse_multi_param(request, "brand")
        price_ranges = _parse_multi_param(request, "price_range")
        min_price = (request.query_params.get("min_price") or "").strip()
        max_price = (request.query_params.get("max_price") or "").strip()

        base_qs = _apply_search(Product.objects.all(), search)

        # Facet querysets (cross-filtered)
        cat_qs = _apply_price_filters(
            base_qs.filter(brand__in=brands) if brands else base_qs,
            price_ranges,
            min_price,
            max_price,
        )
        brand_qs = _apply_price_filters(
            base_qs.filter(category__in=categories) if categories else base_qs,
            price_ranges,
            min_price,
            max_price,
        )
        price_qs = base_qs
        if categories:
            price_qs = price_qs.filter(category__in=categories)
        if brands:
            price_qs = price_qs.filter(brand__in=brands)

        # Final filtered results
        results_qs = base_qs
        if categories:
            results_qs = results_qs.filter(category__in=categories)
        if brands:
            results_qs = results_qs.filter(brand__in=brands)
        results_qs = _apply_price_filters(results_qs, price_ranges, min_price, max_price)

        # Build facet counts preserving catalog order
        all_categories = [c[0] for c in Product.CATEGORY_CHOICES]
        category_facets = []
        for cat in all_categories:
            cnt = cat_qs.filter(category=cat).count()
            if cnt > 0 or cat in categories:
                category_facets.append({"value": cat, "count": cnt})

        all_brands = list(
            Product.objects.order_by("brand").values_list("brand", flat=True).distinct()
        )
        brand_facets = []
        for br in all_brands:
            cnt = brand_qs.filter(brand=br).count()
            if cnt > 0 or br in brands:
                brand_facets.append({"value": br, "count": cnt})

        price_facets = []
        for key, label, low, high in PRICE_BUCKETS:
            if high is None:
                cnt = price_qs.filter(price__gte=low).count()
            else:
                cnt = price_qs.filter(price__gte=low, price__lt=high).count()
            if cnt > 0 or key in price_ranges:
                price_facets.append({"value": key, "label": label, "count": cnt})

        serializer = ProductSerializer(results_qs, many=True)
        return Response(
            {
                "count": results_qs.count(),
                "results": serializer.data,
                "facets": {
                    "categories": category_facets,
                    "brands": brand_facets,
                    "price_ranges": price_facets,
                },
            }
        )


class ProductDetailAPIView(generics.RetrieveAPIView):
    """GET /api/products/<id>/"""

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
