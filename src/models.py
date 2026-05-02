from typing import List, Optional
from pydantic import BaseModel, Field

class Variant(BaseModel):
    size: str
    quantity: int = Field(ge=0, description="Quantity must be 0 or greater")
    sku: Optional[str] = None
    barcode: Optional[str] = None

class Product(BaseModel):
    internal_product_id: Optional[str] = None
    product_title: str
    vendor: str
    color: str
    price: float = Field(gt=0, description="Price must be greater than 0")
    description: Optional[str] = ""
    image_paths: List[str] = Field(default_factory=list)
    status: str = "draft"
    variants: List[Variant] = Field(default_factory=list)

    # Shopify tracking fields
    shopify_product_id: Optional[str] = None
    shopify_variant_ids: List[str] = Field(default_factory=list)
    upload_status: Optional[str] = "pending"
    last_uploaded_at: Optional[str] = None
    error_message: Optional[str] = None
