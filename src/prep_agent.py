import os
import csv
import json
import base64
import typer
from pathlib import Path
from rich.console import Console
from openai import OpenAI

import sys
sys.path.append(str(Path(__file__).parent.parent))
from src.config import Config

app = typer.Typer(help="Shopify Dress Inventory Data Prep Agent")
console = Console()

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

@app.command()
def process(
    target_dir: str = typer.Option("data/raw_inventory", "--dir", "-d", help="Directory containing dress folders"),
    output_csv: str = typer.Option("data/sample_input.csv", "--out", "-o", help="Output CSV file path"),
    vendor: str = typer.Option("Oalan Boutique", "--vendor", "-v", help="Default vendor name")
):
    """
    Scans a directory of dress images, asks for price and sizes, and generates a CSV using OpenAI Vision.
    """
    try:
        Config.validate(require_openai=True)
    except Exception as e:
        console.print(f"[bold red]Configuration Error:[/] {e}")
        raise typer.Exit(1)
        
    client = OpenAI(api_key=Config.OPENAI_API_KEY)
    
    target_path = Path(target_dir)
    if not target_path.exists():
        console.print(f"[bold yellow]Directory not found:[/] {target_dir}. Creating it now...")
        target_path.mkdir(parents=True, exist_ok=True)
        console.print("Please add your dress folders with images into this directory and run again.")
        raise typer.Exit()
        
    # Ensure output CSV exists
    output_path = Path(output_csv)
    file_exists = output_path.exists()
    
    with open(output_path, mode='a', newline='', encoding='utf-8-sig') as csvfile:
        fieldnames = ['internal_product_id', 'title', 'vendor', 'color', 'price', 'description', 'image_paths', 'sizes']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()
            
        folders = [f for f in target_path.iterdir() if f.is_dir()]
        if not folders:
            console.print(f"[yellow]No folders found in {target_dir}.[/yellow]")
            raise typer.Exit()
            
        for folder in folders:
            images = [img for img in folder.iterdir() if img.suffix.lower() in ('.jpg', '.jpeg', '.png')]
            if not images:
                continue
                
            console.print(f"\n[bold cyan]--- Processing Folder: {folder.name} ---[/bold cyan]")
            
            # Interactive Prompts
            price = typer.prompt("Enter Price (e.g. 50.00)")
            sizes = typer.prompt("Enter Sizes (e.g. S;M;L)")
            
            console.print("Analyzing first image with AI...")
            base64_image = encode_image(images[0])
            
            try:
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a straightforward data-entry assistant for a Shopify dress store. "
                                       "Look at the attached image of a dress and provide a very simple, literal title, "
                                       "a one-sentence factual description, and the color. "
                                       "DO NOT use fancy, fluffy, or overly poetic marketing language. Be literal and concise. "
                                       "Output JSON exactly in this format: {\"title\": \"...\", \"description\": \"...\", \"color\": \"...\"}"
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    response_format={ "type": "json_object" },
                    max_tokens=300
                )
                
                content = response.choices[0].message.content
                ai_data = json.loads(content)
                
                title = ai_data.get("title", folder.name)
                description = ai_data.get("description", "")
                color = ai_data.get("color", "Unknown")
                
                console.print(f"[green]AI Result:[/green] Title: '{title}' | Color: '{color}'")
                console.print(f"[dim]Desc: {description}[/dim]")
                
            except Exception as e:
                console.print(f"[bold red]AI Generation failed:[/] {e}")
                title = folder.name
                description = ""
                color = ""

            image_paths_str = ";".join([str(img).replace('\\', '/') for img in images])
            
            row = {
                'internal_product_id': folder.name,
                'title': title,
                'vendor': vendor,
                'color': color,
                'price': price,
                'description': description,
                'image_paths': image_paths_str,
                'sizes': sizes
            }
            
            writer.writerow(row)
            console.print(f"[bold green]Saved {folder.name} to CSV![/bold green]")
            
    console.print(f"\n[bold green]Finished processing! Data appended to {output_csv}[/bold green]")

if __name__ == "__main__":
    app()
