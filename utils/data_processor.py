def calculate_total_revenue(transactions):
    """
    Calculates total revenue from all transactions
    Returns: float (total revenue)
    """
    total_revenue = 0.0

    for txn in transactions:
        total_revenue += txn['Quantity'] * txn['UnitPrice']

    return total_revenue


def region_wise_sales(transactions):
    """
    Analyzes sales by region
    Returns: dictionary with region statistics
    """
    region_summary = {}
    overall_total = 0.0

    # Step 1: total sales & transaction count per region
    for txn in transactions:
        region = txn['Region']
        amount = txn['Quantity'] * txn['UnitPrice']
        overall_total += amount

        if region not in region_summary:
            region_summary[region] = {
                'total_sales': 0.0,
                'transaction_count': 0
            }

        region_summary[region]['total_sales'] += amount
        region_summary[region]['transaction_count'] += 1

    # Step 2: percentage calculation
    for region in region_summary:
        percentage = (region_summary[region]['total_sales'] / overall_total) * 100
        region_summary[region]['percentage'] = round(percentage, 2)

    # Step 3: sort by total_sales (descending)
        sorted_regions = dict(
            sorted(
                region_summary.items(),
                key=lambda item: item[1]['total_sales'],
                reverse=True
            )
        )
    return region_summary


def top_selling_products(transactions, n=5):
    """
    Finds top n products by total quantity sold

    Returns: list of tuples
    (ProductName, TotalQuantity, TotalRevenue)
    """
    product_summary = {}

    # Aggregate quantity and revenue per product
    for txn in transactions:
        product = txn['ProductName']
        quantity = txn['Quantity']
        revenue = txn['Quantity'] * txn['UnitPrice']

        if product not in product_summary:
            product_summary[product] = {
                'total_quantity': 0,
                'total_revenue': 0.0
            }

        product_summary[product]['total_quantity'] += quantity
        product_summary[product]['total_revenue'] += revenue

    # Convert to list of tuples
    product_list = [
        (product,
         data['total_quantity'],
         data['total_revenue'])
        for product, data in product_summary.items()
    ]

    # Sort by total quantity sold (descending)
    product_list.sort(key=lambda x: x[1], reverse=True)

    # Return top n products
    return product_list[:n]


def customer_analysis(transactions):
    """
    Analyzes customer purchase patterns

    Returns: dictionary of customer statistics
    """
    customer_summary = {}

    # Aggregate data per customer
    for txn in transactions:
        customer = txn['CustomerID']
        product = txn['ProductName']
        amount = txn['Quantity'] * txn['UnitPrice']

        if customer not in customer_summary:
            customer_summary[customer] = {
                'total_spent': 0.0,
                'purchase_count': 0,
                'products_bought': set()   # use set to ensure uniqueness
            }

        customer_summary[customer]['total_spent'] += amount
        customer_summary[customer]['purchase_count'] += 1
        customer_summary[customer]['products_bought'].add(product)

    # Final calculations (avg order value + cleanup)
    for customer in customer_summary:
        total_spent = customer_summary[customer]['total_spent']
        purchase_count = customer_summary[customer]['purchase_count']

        avg_order_value = total_spent / purchase_count

        customer_summary[customer]['avg_order_value'] = round(avg_order_value, 2)
        customer_summary[customer]['products_bought'] = list(
            customer_summary[customer]['products_bought']
        )

    # Sort by total_spent descending
    sorted_customers = dict(
        sorted(
            customer_summary.items(),
            key=lambda item: item[1]['total_spent'],
            reverse=True
        )
    )

    return sorted_customers

def daily_sales_trend(transactions):
    """
    Analyzes sales trends by date

    Returns: dictionary sorted by date
    """
    daily_summary = {}

    # Group by date and aggregate metrics
    for txn in transactions:
        date = txn['Date']
        customer = txn['CustomerID']
        amount = txn['Quantity'] * txn['UnitPrice']

        if date not in daily_summary:
            daily_summary[date] = {
                'revenue': 0.0,
                'transaction_count': 0,
                'unique_customers': set()   # use set for uniqueness
            }

        daily_summary[date]['revenue'] += amount
        daily_summary[date]['transaction_count'] += 1
        daily_summary[date]['unique_customers'].add(customer)

    # Finalize unique customer counts
    for date in daily_summary:
        daily_summary[date]['unique_customers'] = len(
            daily_summary[date]['unique_customers']
        )

    # Sort chronologically by date
    sorted_daily_summary = dict(sorted(daily_summary.items()))

    return sorted_daily_summary

def find_peak_sales_day(transactions):
    """
    Identifies the date with highest revenue

    Returns: tuple (date, revenue, transaction_count)
    """
    daily_summary = {}

    # Aggregate revenue and transaction count per date
    for txn in transactions:
        date = txn['Date']
        amount = txn['Quantity'] * txn['UnitPrice']

        if date not in daily_summary:
            daily_summary[date] = {
                'revenue': 0.0,
                'transaction_count': 0
            }

        daily_summary[date]['revenue'] += amount
        daily_summary[date]['transaction_count'] += 1

    # Find peak sales day
    peak_date = None
    max_revenue = 0.0
    peak_txn_count = 0

    for date, stats in daily_summary.items():
        if stats['revenue'] > max_revenue:
            max_revenue = stats['revenue']
            peak_date = date
            peak_txn_count = stats['transaction_count']

    return (peak_date, max_revenue, peak_txn_count)


def low_performing_products(transactions, threshold=10):
    """
    Identifies products with low sales

    Returns: list of tuples
    (ProductName, TotalQuantity, TotalRevenue)
    """
    product_summary = {}

    # Aggregate quantity and revenue per product
    for txn in transactions:
        product = txn['ProductName']
        quantity = txn['Quantity']
        revenue = txn['Quantity'] * txn['UnitPrice']

        if product not in product_summary:
            product_summary[product] = {
                'total_quantity': 0,
                'total_revenue': 0.0
            }

        product_summary[product]['total_quantity'] += quantity
        product_summary[product]['total_revenue'] += revenue

    # Filter products with total quantity below threshold
    low_products = [
        (product,
         data['total_quantity'],
         data['total_revenue'])
        for product, data in product_summary.items()
        if data['total_quantity'] < threshold
    ]

    # Sort by total quantity ascending
    low_products.sort(key=lambda x: x[1])

    return low_products

