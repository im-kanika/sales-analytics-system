from datetime import datetime
from collections import defaultdict

def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    """
    Generates a comprehensive formatted text report
    """

    import os
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    # ---------- BASIC METRICS ----------
    total_transactions = len(transactions)
    total_revenue = sum(t['Quantity'] * t['UnitPrice'] for t in transactions)
    avg_order_value = total_revenue / total_transactions if total_transactions else 0

    dates = sorted(t['Date'] for t in transactions)
    date_range = f"{dates[0]} to {dates[-1]}" if dates else "N/A"

    # ---------- REGION SUMMARY ----------
    region_data = defaultdict(lambda: {'revenue': 0.0, 'count': 0})

    for t in transactions:
        amt = t['Quantity'] * t['UnitPrice']
        region_data[t['Region']]['revenue'] += amt
        region_data[t['Region']]['count'] += 1

    region_sorted = sorted(
        region_data.items(),
        key=lambda x: x[1]['revenue'],
        reverse=True
    )

    # ---------- PRODUCT SUMMARY ----------
    product_data = defaultdict(lambda: {'qty': 0, 'rev': 0.0})

    for t in transactions:
        product_data[t['ProductName']]['qty'] += t['Quantity']
        product_data[t['ProductName']]['rev'] += t['Quantity'] * t['UnitPrice']

    top_products = sorted(
        product_data.items(),
        key=lambda x: x[1]['qty'],
        reverse=True
    )[:5]

    # ---------- CUSTOMER SUMMARY ----------
    customer_data = defaultdict(lambda: {'spent': 0.0, 'count': 0})

    for t in transactions:
        amt = t['Quantity'] * t['UnitPrice']
        customer_data[t['CustomerID']]['spent'] += amt
        customer_data[t['CustomerID']]['count'] += 1

    top_customers = sorted(
        customer_data.items(),
        key=lambda x: x[1]['spent'],
        reverse=True
    )[:5]

    # ---------- DAILY TREND ----------
    daily_data = defaultdict(lambda: {'rev': 0.0, 'count': 0, 'customers': set()})

    for t in transactions:
        amt = t['Quantity'] * t['UnitPrice']
        daily_data[t['Date']]['rev'] += amt
        daily_data[t['Date']]['count'] += 1
        daily_data[t['Date']]['customers'].add(t['CustomerID'])

    daily_sorted = sorted(daily_data.items())

    # ---------- PRODUCT PERFORMANCE ----------
    peak_day = max(daily_data.items(), key=lambda x: x[1]['rev'])
    low_products = [p for p in product_data.items() if p[1]['qty'] < 10]

    region_avg = {
        r: data['revenue'] / data['count']
        for r, data in region_data.items()
    }

    # ---------- API ENRICHMENT ----------
    enriched_success = [t for t in enriched_transactions if t['API_Match']]
    enriched_fail = [t['ProductName'] for t in enriched_transactions if not t['API_Match']]
    enrichment_rate = (len(enriched_success) / len(enriched_transactions)) * 100

    # ---------- WRITE REPORT ----------
    with open(output_file, 'w', encoding='utf-8') as f:

        f.write("=" * 50 + "\n")
        f.write("           SALES ANALYTICS REPORT\n")
        f.write(f"     Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"     Records Processed: {total_transactions}\n")
        f.write("=" * 50 + "\n\n")

        f.write("OVERALL SUMMARY\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total Revenue:        ₹{total_revenue:,.2f}\n")
        f.write(f"Total Transactions:   {total_transactions}\n")
        f.write(f"Average Order Value:  ₹{avg_order_value:,.2f}\n")
        f.write(f"Date Range:           {date_range}\n\n")

        f.write("REGION-WISE PERFORMANCE\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Region':10}{'Sales':15}{'% Total':12}{'Txns'}\n")
        for r, d in region_sorted:
            pct = (d['revenue'] / total_revenue) * 100
            f.write(f"{r:10}₹{d['revenue']:,.0f}     {pct:6.2f}%      {d['count']}\n")
        f.write("\n")

        f.write("TOP 5 PRODUCTS\n")
        f.write("-" * 50 + "\n")
        f.write("Rank  Product              Qty   Revenue\n")
        for i, (p, d) in enumerate(top_products, 1):
            f.write(f"{i:<5} {p:20} {d['qty']:>5}  ₹{d['rev']:,.0f}\n")
        f.write("\n")

        f.write("TOP 5 CUSTOMERS\n")
        f.write("-" * 50 + "\n")
        f.write("Rank  Customer   Spent        Orders\n")
        for i, (c, d) in enumerate(top_customers, 1):
            f.write(f"{i:<5} {c:10} ₹{d['spent']:,.0f}   {d['count']}\n")
        f.write("\n")

        f.write("DAILY SALES TREND\n")
        f.write("-" * 50 + "\n")
        f.write("Date        Revenue     Txns  Customers\n")
        for d, v in daily_sorted:
            f.write(f"{d}  ₹{v['rev']:,.0f}   {v['count']}      {len(v['customers'])}\n")
        f.write("\n")

        f.write("PRODUCT PERFORMANCE ANALYSIS\n")
        f.write("-" * 50 + "\n")
        f.write(f"Best Selling Day: {peak_day[0]} (₹{peak_day[1]['rev']:,.0f})\n")
        f.write("Low Performing Products:\n")
        for p, d in low_products:
            f.write(f" - {p} (Qty: {d['qty']})\n")

        f.write("\nAverage Transaction Value per Region:\n")
        for r, avg in region_avg.items():
            f.write(f" - {r}: ₹{avg:,.2f}\n")

        f.write("\nAPI ENRICHMENT SUMMARY\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total Enriched: {len(enriched_success)}\n")
        f.write(f"Success Rate: {enrichment_rate:.2f}%\n")
        f.write("Unmatched Products:\n")
        for p in set(enriched_fail):
            f.write(f" - {p}\n")

    print(f"Sales report generated successfully at {output_file}")
