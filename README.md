# Shopify Dress Inventory Agent

An automated, local-first inventory management system designed for a Shopify dress boutique. This tool streamlines the process of taking local photos of dresses and securely turning them into Shopify Draft Products ready for review.

## 🌟 What It Does

The system is composed of two primary agents:

### 1. Data Prep Agent (`prep_agent.py`)
- **AI Vision Integration:** Iterates through local folders containing dress images and uses OpenAI's GPT-4o Vision API to automatically generate a concise, literal product title, factual description, and color.
- **Interactive Prompts:** Asks the user for the dress price and size variants (e.g., `S;M;L`).
- **CSV Generation:** Aggregates all extracted and manually entered data, along with local image paths, into a local CSV file (`data/sample_input.csv` by default) for review before uploading.

### 2. Inventory Upload Agent (`cli.py`)
- **Strict Validation:** Reads the CSV and uses Pydantic to ensure all data is valid (e.g., prices are positive, sizes match allowed formats, titles aren't empty) before attempting any uploads.
- **Dry-Run Mode:** Simulates the upload process and outputs exactly what *would* be created in Shopify, without actually modifying your live store.
- **Shopify GraphQL Integration:** Securely uploads validated products with their variants (sizes/colors) and local images to a specific Shopify Location as **Draft Products**. This ensures nothing goes live without final human review.

## 🏗 Architecture Decisions

- **Local-First & Review-Centric:** Rather than immediately syncing images to Shopify, data is first dumped into a local CSV file. This acts as a staging ground where the user can manually correct AI-generated descriptions or prices before uploading.
- **Draft Mode by Default:** All items are uploaded as Drafts. This is a deliberate safety mechanism to prevent incomplete or erroneous products from going live to customers.
- **Pydantic for Data Validation:** Strong typing and validation ensure that Shopify API calls won't fail due to malformed data (like missing titles or negative prices).
- **GraphQL over REST:** Uses Shopify's modern GraphQL API for efficient, single-request creation of products, media, and inventory levels.
- **CLI-Driven (Typer & Rich):** Built as a command-line application using `typer` and `rich` to provide a fast, scriptable, and visually pleasing terminal interface with tables and colored logs.

## 🚀 How to Use It

### 1. Setup

Clone the repository and set up a virtual environment:

```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configuration

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

You will need:
- `OPENAI_API_KEY`: For the Data Prep AI vision.
- `SHOPIFY_STORE_URL`: Your `.myshopify.com` domain.
- `SHOPIFY_ACCESS_TOKEN`: A Shopify Admin API access token.
- `SHOPIFY_LOCATION_ID`: The ID of the specific Shopify Location where this inventory will be stocked.

### 3. Prepare Your Data

Create a directory (e.g., `data/raw_inventory/`) and inside it, create one folder per dress containing its images (e.g., `data/raw_inventory/dress_001/img1.jpg`).

Run the Data Prep Agent:

```bash
python src/prep_agent.py --dir data/raw_inventory --out data/inventory.csv
```
The agent will prompt you for prices and sizes, analyze the images, and output an `inventory.csv` file.

### 4. Validate and Upload

First, run a **dry-run** to validate your CSV and see what will be created:

```bash
python src/cli.py --file data/inventory.csv --dry-run
```

Once you're happy with the dry-run summary, run the actual upload:

```bash
python src/cli.py --file data/inventory.csv
```

The CLI will output the Shopify Product IDs and direct review links for the newly created draft products!
