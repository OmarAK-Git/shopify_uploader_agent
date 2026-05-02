import csv
import os
from typing import List, Optional
from src.models import Product, Variant

def parse_semicolon_list(value: str) -> List[str]:
    """Helper to parse a semicolon-separated string into a list of non-empty strings."""
    if not value:
        return []
    return [item.strip() for item in value.split(';') if item.strip()]

def load_products_from_csv(file_path: str) -> List[Product]:
    """
    Loads products from a CSV file.
    Expected CSV columns:
    internal_product_id, title, vendor, color, price, description, image_paths, sizes
    """
    products = []
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV file not found: {file_path}")
        
    with open(file_path, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2): # 1-indexed plus header
            try:
                # Parse basic fields
                internal_id = row.get('internal_product_id', '').strip() or None
                title = row.get('title', '').strip()
                vendor = row.get('vendor', '').strip()
                color = row.get('color', '').strip()
                
                # Parse price
                price_str = row.get('price', '').strip()
                price = float(price_str) if price_str else 0.0
                
                description = row.get('description', '').strip()
                
                # Parse image paths
                images_str = row.get('image_paths', '')
                image_paths = parse_semicolon_list(images_str)
                
                # Parse sizes and create variants
                sizes_str = row.get('sizes', '')
                sizes = parse_semicolon_list(sizes_str)
                
                variants = []
                for size in sizes:
                    variants.append(Variant(size=size, quantity=1)) # Default quantity 1 for basement stock
                
                # Construct Product
                product = Product(
                    internal_product_id=internal_id,
                    product_title=title,
                    vendor=vendor,
                    color=color,
                    price=price,
                    description=description,
                    image_paths=image_paths,
                    variants=variants
                )
                products.append(product)
                
            except Exception as e:
                raise ValueError(f"Error parsing row {row_num} in {file_path}: {e}")
                
    return products
