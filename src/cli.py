import typer
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table

# Add the project root to sys.path so we can import from src
sys.path.append(str(Path(__file__).parent.parent))

from src.data_loader import load_products_from_csv
from src.validator import validate_product
from src.shopify_client import ShopifyClient

app = typer.Typer(help="Shopify Dress Inventory Upload Agent")
console = Console()

@app.command()
def upload(
    file: str = typer.Option(..., "--file", "-f", help="Path to the CSV file containing dress inventory"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run validation and simulation without making API calls")
):
    """
    Reads a CSV file of dress inventory and uploads to Shopify as draft products.
    """
    try:
        products = load_products_from_csv(file)
        console.print(f"[bold green]Loaded {len(products)} products from {file}[/bold green]")
        
        # We only initialize the client if there's no dry run, or if we want to ensure config is valid.
        # It's good to initialize to validate config early.
        client = ShopifyClient()
        
        if not dry_run:
            console.print("Testing connection to Shopify...")
            if not client.test_connection():
                console.print("[bold red]Failed to connect to Shopify. Check your .env file.[/bold red]")
                raise typer.Exit(1)
            console.print("[bold green]Connection successful![/bold green]")

        for product in products:
            console.print(f"\n[bold blue]Processing:[/] {product.product_title} ({product.color})")
            
            # Validation
            is_valid, errors = validate_product(product)
            if not is_valid:
                console.print(f"[bold red]Validation failed for {product.product_title}:[/bold red]")
                for error in errors:
                    console.print(f"  - {error}")
                continue
                
            # Upload or Dry Run
            if dry_run:
                summary = client.dry_run_upload(product)
                table = Table(title=f"Dry Run Summary: {product.product_title}")
                table.add_column("Key", style="cyan")
                table.add_column("Value", style="magenta")
                
                for k, v in summary.items():
                    table.add_row(str(k), str(v))
                    
                console.print(table)
            else:
                console.print(f"Uploading {product.product_title}...")
                try:
                    result = client.upload_product(product)
                    console.print(f"[bold green]Success![/bold green] Product created as Draft.")
                    console.print(f"Shopify Product ID: {result['shopify_product_id']}")
                    console.print(f"Review Link: [link={result['product_url']}]{result['product_url']}[/link]")
                except Exception as e:
                    console.print(f"[bold red]Upload failed:[/bold red] {e}")

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
