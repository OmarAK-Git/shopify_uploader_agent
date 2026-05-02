from typing import Tuple, List, Optional
from src.models import Product

def validate_product(product: Product) -> Tuple[bool, List[str]]:
    """
    Validates a product against the business rules.
    Returns (is_valid, list_of_errors).
    """
    errors = []

    if not product.product_title or not product.product_title.strip():
        errors.append("Product title is required.")

    if product.price is None or product.price <= 0:
        errors.append("Price must be greater than 0.")

    if not product.image_paths or len(product.image_paths) == 0:
        errors.append("At least one image path is required.")

    if not product.variants or len(product.variants) == 0:
        errors.append("At least one size variant is required.")

    for i, variant in enumerate(product.variants):
        if not variant.size or not variant.size.strip():
            errors.append(f"Variant at index {i} is missing a size.")
        
        # Auto-generate SKU if missing (basic generation)
        if not variant.sku:
            base_sku = product.product_title.replace(" ", "").upper()[:10]
            color_part = product.color.replace(" ", "").upper()[:3]
            size_part = variant.size.replace(" ", "").upper()
            variant.sku = f"{base_sku}-{color_part}-{size_part}"

    is_valid = len(errors) == 0
    return is_valid, errors
