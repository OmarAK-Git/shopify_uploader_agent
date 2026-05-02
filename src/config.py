import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SHOPIFY_SHOP = os.getenv("SHOPIFY_SHOP")
    SHOPIFY_STORE_URL = os.getenv("SHOPIFY_STORE_URL")
    SHOPIFY_CLIENT_ID = os.getenv("SHOPIFY_CLIENT_ID")
    SHOPIFY_CLIENT_SECRET = os.getenv("SHOPIFY_CLIENT_SECRET")
    SHOPIFY_API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2024-04")
    SHOPIFY_ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN")
    SHOPIFY_LOCATION_ID = os.getenv("SHOPIFY_LOCATION_ID")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    @classmethod
    def validate(cls, require_openai=False):
        missing = []
        if not cls.SHOPIFY_STORE_URL:
            missing.append("SHOPIFY_STORE_URL")
            
        if not cls.SHOPIFY_ACCESS_TOKEN and not (cls.SHOPIFY_CLIENT_ID and cls.SHOPIFY_CLIENT_SECRET):
            missing.append("SHOPIFY_ACCESS_TOKEN OR (SHOPIFY_CLIENT_ID & SHOPIFY_CLIENT_SECRET)")
            
        if not cls.SHOPIFY_LOCATION_ID:
            missing.append("SHOPIFY_LOCATION_ID")
            
        if require_openai and not cls.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY")
            
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    @classmethod
    def get_base_url(cls) -> str:
        # Ensure url format is correct (e.g. without protocol and trailing slashes)
        store_domain = cls.SHOPIFY_STORE_URL.replace("https://", "").replace("http://", "").strip("/")
        return f"https://{store_domain}/admin/api/{cls.SHOPIFY_API_VERSION}"
