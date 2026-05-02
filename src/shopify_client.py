import requests
import base64
import os
from typing import List, Dict, Any
from src.config import Config
from src.models import Product
from src.models import Product

class ShopifyClient:
    def __init__(self):
        Config.validate()
        self.base_url = Config.get_base_url()
        self.access_token = Config.SHOPIFY_ACCESS_TOKEN
        
        # Programmatically request access token if we only have Client ID and Secret
        if not self.access_token:
            self.access_token = self._get_client_credentials_token()
            
        self.headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": self.access_token
        }
        self.location_id = Config.SHOPIFY_LOCATION_ID

    def _get_client_credentials_token(self) -> str:
        """Exchanges Client ID and Secret for an Access Token."""
        store_domain = Config.SHOPIFY_STORE_URL.replace("https://", "").replace("http://", "").strip("/")
        auth_url = f"https://{store_domain}/admin/oauth/access_token"
        
        payload = {
            "client_id": Config.SHOPIFY_CLIENT_ID,
            "client_secret": Config.SHOPIFY_CLIENT_SECRET,
            "grant_type": "client_credentials"
        }
        
        response = requests.post(auth_url, data=payload)
        if response.status_code == 200:
            return response.json().get("access_token")
        else:
            raise Exception(f"Failed to get access token via client credentials: {response.status_code} - {response.text}")

    def test_connection(self) -> bool:
        """Tests the authentication by calling the shop endpoint."""
        url = f"{self.base_url}/shop.json"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return True
        else:
            print(f"Connection failed: {response.status_code} - {response.text}")
            return False

    def dry_run_upload(self, product: Product) -> Dict[str, Any]:
        """
        Simulates the upload process without making write API calls to Shopify.
        Returns a summary of what would happen.
        """
        summary = {
            "title": product.product_title,
            "status": "dry-run",
            "action": "Would create draft product",
            "variants_to_create": [v.size for v in product.variants],
            "images_to_upload": product.image_paths,
            "inventory_location": self.location_id
        }
        return summary

    def upload_product(self, product: Product) -> Dict[str, Any]:
        """
        Uploads the product to Shopify as a Draft, including images and variants.
        Sets inventory at the configured location.
        """
        # 1. Prepare Images
        images_payload = []
        for img_path in product.image_paths:
            if os.path.exists(img_path):
                with open(img_path, "rb") as f:
                    encoded_img = base64.b64encode(f.read()).decode("utf-8")
                images_payload.append({
                    "attachment": encoded_img,
                    "filename": os.path.basename(img_path)
                })
            else:
                print(f"Warning: Image not found {img_path}")

        # 2. Prepare Variants
        variants_payload = []
        for variant in product.variants:
            v_dict = {
                "option1": variant.size,
                "price": str(product.price),
                "sku": variant.sku,
                "barcode": variant.barcode,
                "inventory_management": "shopify"
            }
            variants_payload.append(v_dict)

        # 3. Prepare Product Payload
        product_payload = {
            "product": {
                "title": product.product_title,
                "body_html": product.description,
                "vendor": product.vendor,
                "status": "draft",
                "options": [{"name": "Size"}],
                "variants": variants_payload,
                "images": images_payload
            }
        }

        # 4. Create Product in Shopify
        url = f"{self.base_url}/products.json"
        response = requests.post(url, headers=self.headers, json=product_payload)
        
        if response.status_code not in (200, 201):
            product.upload_status = "failed"
            product.error_message = response.text
            raise Exception(f"Failed to create product in Shopify: {response.status_code} - {response.text}")
            
        response_data = response.json()
        shopify_product = response_data.get("product", {})
        product.shopify_product_id = str(shopify_product.get("id"))
        
        # 5. Set Inventory
        # Shopify creates inventory items for the variants. We need to set their quantities.
        for index, sp_variant in enumerate(shopify_product.get("variants", [])):
            product.shopify_variant_ids.append(str(sp_variant.get("id")))
            inventory_item_id = sp_variant.get("inventory_item_id")
            # The order of variants returned usually matches the order we sent.
            # Assuming it matches for now:
            quantity = product.variants[index].quantity if index < len(product.variants) else 0
            
            if inventory_item_id and quantity > 0:
                inv_url = f"{self.base_url}/inventory_levels/set.json"
                inv_payload = {
                    "location_id": self.location_id,
                    "inventory_item_id": inventory_item_id,
                    "available": quantity
                }
                inv_response = requests.post(inv_url, headers=self.headers, json=inv_payload)
                if inv_response.status_code != 200:
                    print(f"Warning: Failed to set inventory for variant {sp_variant.get('id')}: {inv_response.text}")
                    
        product.upload_status = "success"
        
        return {
            "status": "success",
            "shopify_product_id": product.shopify_product_id,
            "product_url": f"https://{Config.SHOPIFY_STORE_URL}/admin/products/{product.shopify_product_id}"
        }
