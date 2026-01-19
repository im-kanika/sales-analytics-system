from utils.file_handler import read_sales_data, parse_transactions, validate_and_filter
from utils.data_processor import (
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products
)
from utils.api_handler import (
    fetch_all_products,
    create_product_mapping,
    enrich_sales_data,
    save_enriched_data
)
from utils.report_generator import generate_sales_report
from datetime import datetime


def main():
    try:
        print("=" * 40)
        print("SALES ANALYTICS SYSTEM")
        print("=" * 40)

        # 1. Read sales data
        print("\n[1/10] Reading sales data...")
        raw_lines = read_sales_data("data/sales_data.txt")

        print(f"✓ Successfully read {len(raw_lines)} transactions")

        # 2. Parse and clean data
        print("\n[2/10] Parsing and cleaning data...")
        parsed_transactions = parse_transactions(raw_lines)
        print(f"✓ Parsed {len(parsed_transactions)} records")

        # 3. Validate data FIRST
        print("\n[3/10] Validating transactions...")
        valid_transactions, invalid_count, _ = validate_and_filter(parsed_transactions)
        print(f"✓ Valid: {len(valid_transactions)} | Invalid: {invalid_count}")

        if not valid_transactions:
            print("❌ No valid transactions available. Exiting.")
            return

        # Display filter options
        regions = sorted(set(t['Region'] for t in valid_transactions if t.get('Region')))
        amounts = [t['Quantity'] * t['UnitPrice'] for t in valid_transactions]

        print("\nFilter Options Available:")
        print("Regions:", ", ".join(regions))
        print(f"Amount Range: ₹{int(min(amounts))} - ₹{int(max(amounts))}")

        # 4. Ask user for filtering
        apply_filter = input("\nDo you want to filter data? (y/n): ").strip().lower()

        if apply_filter == 'y':
            region_input = input("Enter region (or press Enter to skip): ").strip().title()
            min_amt_input = input("Enter minimum amount (or press Enter to skip): ").strip()
            max_amt_input = input("Enter maximum amount (or press Enter to skip): ").strip()

            region = region_input if region_input else None
            min_amt = float(min_amt_input) if min_amt_input else None
            max_amt = float(max_amt_input) if max_amt_input else None

            valid_transactions, invalid_count, _ = validate_and_filter(
                valid_transactions,
                region=region,
                min_amount=min_amt,
                max_amount=max_amt
            )

            print(f"✓ After filtering: {len(valid_transactions)} records")

            if not valid_transactions:
                print("❌ No data left after filtering. Exiting.")
                return

        # 5. Data analysis
        print("\n[5/10] Analyzing sales data...")
        region_wise_sales(valid_transactions)
        top_selling_products(valid_transactions)
        customer_analysis(valid_transactions)
        daily_trend = daily_sales_trend(valid_transactions)

        peak_day = find_peak_sales_day(valid_transactions) if daily_trend else None
        low_performing_products(valid_transactions)

        print("✓ Analysis complete")

        # 6. API fetch
        print("\n[6/10] Fetching product data from API...")
        api_products = fetch_all_products()
        print(f"✓ Fetched {len(api_products)} products")

        # 7. Enrichment
        print("\n[7/10] Enriching sales data...")
        product_mapping = create_product_mapping(api_products)
        enriched_transactions = enrich_sales_data(valid_transactions, product_mapping)

        enriched_count = sum(1 for t in enriched_transactions if t['API_Match'])
        success_rate = (enriched_count / len(enriched_transactions)) * 100

        print(f"✓ Enriched {enriched_count}/{len(enriched_transactions)} transactions ({success_rate:.1f}%)")

        # 8. Save enriched data
        print("\n[8/10] Saving enriched data...")
        save_enriched_data(enriched_transactions)
        print("✓ Saved to: data/enriched_sales_data.txt")

        # 9. Generate report
        print("\n[9/10] Generating report...")
        generate_sales_report(valid_transactions, enriched_transactions)
        print("✓ Report saved to: output/sales_report.txt")

        # 10. Complete
        print("\n[10/10] Process Complete!")
        print("=" * 40)

    except Exception as e:
        print("\n❌ An unexpected error occurred.")
        print("Error details:", str(e))
        print("Please check inputs or logs and try again.")


if __name__ == "__main__":
    main()
