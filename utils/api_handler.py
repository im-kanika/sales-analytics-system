import requests

def fetch_all_products():
    """
    Fetches all products from DummyJSON API

    Returns: list of product dictionaries
    """
    url = "https://dummyjson.com/products?limit=100"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # raises error for 4xx/5xx

        data = response.json()
        products = data.get("products", [])

        result = []
        for p in products:
            result.append({
                'id': p.get('id'),
                'title': p.get('title'),
                'category': p.get('category'),
                'brand': p.get('brand'),
                'price': p.get('price'),
                'rating': p.get('rating')
            })

        print(f"Successfully fetched {len(result)} products from API")
        return result

    except requests.exceptions.RequestException as e:
        print("Failed to fetch products from API")
        print("Error:", e)
        return []
    

def create_product_mapping(api_products):
    """
    Creates a mapping of product IDs to product info

    Parameters: api_products from fetch_all_products()

    Returns: dictionary mapping product IDs to info
    """
    product_mapping = {}

    for product in api_products:
        product_id = product.get('id')

        if product_id is None:
            continue

        product_mapping[product_id] = {
            'title': product.get('title'),
            'category': product.get('category'),
            'brand': product.get('brand'),
            'rating': product.get('rating')
        }

    return product_mapping

def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product information
    Returns: list of enriched transaction dictionaries
    """
    enriched_transactions = []

    for txn in transactions:
        enriched_txn = txn.copy()

        # Default API fields
        enriched_txn['API_Category'] = None
        enriched_txn['API_Brand'] = None
        enriched_txn['API_Rating'] = None
        enriched_txn['API_Match'] = False

        try:
            # Extract numeric product ID (P101 -> 101)
            product_id_str = txn.get('ProductID', '')
            numeric_id = int(product_id_str.replace('P', ''))

            # Enrich if product exists in API mapping
            if numeric_id in product_mapping:
                api_product = product_mapping[numeric_id]
                enriched_txn['API_Category'] = api_product.get('category')
                enriched_txn['API_Brand'] = api_product.get('brand')
                enriched_txn['API_Rating'] = api_product.get('rating')
                enriched_txn['API_Match'] = True

        except Exception:
            # Gracefully handle any parsing or lookup errors
            pass

        enriched_transactions.append(enriched_txn)

    return enriched_transactions

def save_enriched_data(enriched_transactions, filename='data/enriched_sales_data.txt'):
    """
    Saves enriched transactions back to file using pipe delimiter
    """
    if not enriched_transactions:
        print("No enriched data to save.")
        return

    # Ensure output directory exists
    import os
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    headers = [
        'TransactionID', 'Date', 'ProductID', 'ProductName',
        'Quantity', 'UnitPrice', 'CustomerID', 'Region',
        'API_Category', 'API_Brand', 'API_Rating', 'API_Match'
    ]

    with open(filename, 'w', encoding='utf-8') as file:
        # Write header
        file.write('|'.join(headers) + '\n')

        # Write data rows
        for txn in enriched_transactions:
            row = []
            for field in headers:
                value = txn.get(field)
                row.append("" if value is None else str(value))
            file.write('|'.join(row) + '\n')

    print(f"Enriched data successfully saved to {filename}")



