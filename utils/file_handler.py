def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues
    Returns: list of raw lines (strings)
    """
    encodings = ['utf-8', 'latin-1', 'cp1252']

    for encoding in encodings:
        try:
            with open(filename, 'r', encoding=encoding) as file:
                lines = file.readlines()

                # Remove header
                lines = lines[1:]

                # Remove empty lines and strip newline characters
                cleaned_lines = []
                for line in lines:
                    line = line.strip()
                    if line:
                        cleaned_lines.append(line)

                return cleaned_lines

        except UnicodeDecodeError:
            continue

        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []

    print("Error: Unable to read file with supported encodings.")
    return []

def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries
    Returns: list of dictionaries
    """
    parsed_data = []

    for line in raw_lines:
        fields = line.split('|')

        # Skip rows with incorrect number of fields
        if len(fields) != 8:
            continue

        try:
            transaction_id = fields[0]
            date = fields[1]
            product_id = fields[2]

            # Clean product name
            product_name = fields[3].replace(',', '')

            # Convert quantity
            quantity = int(fields[4])

            # Convert unit price
            unit_price = float(fields[5].replace(',', ''))

            customer_id = fields[6]
            region = fields[7]

            parsed_data.append({
                'TransactionID': transaction_id,
                'Date': date,
                'ProductID': product_id,
                'ProductName': product_name,
                'Quantity': quantity,
                'UnitPrice': unit_price,
                'CustomerID': customer_id,
                'Region': region
            })

        except ValueError:
            # Skip rows with conversion issues
            continue

    return parsed_data


def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters
    Returns: tuple (valid_transactions, invalid_count, filter_summary)
    """
    valid_transactions = []
    invalid_count = 0

    filter_summary = {
        'total_input': len(transactions),
        'invalid': 0,
        'filtered_by_region': 0,
        'filtered_by_amount': 0,
        'final_count': 0
    }

    # ---------- STEP 1: VALIDATION ----------
    for txn in transactions:

        required_fields = [
            txn.get('TransactionID'),
            txn.get('ProductID'),
            txn.get('CustomerID'),
            txn.get('Region')
        ]

        if not all(required_fields):
            invalid_count += 1
            continue

        if not txn['TransactionID'].startswith('T'):
            invalid_count += 1
            continue

        if not txn['ProductID'].startswith('P'):
            invalid_count += 1
            continue

        if not txn['CustomerID'].startswith('C'):
            invalid_count += 1
            continue

        if txn['Quantity'] <= 0 or txn['UnitPrice'] <= 0:
            invalid_count += 1
            continue

        valid_transactions.append(txn)

    # ---------- DISPLAY INFO ----------
    regions = sorted({txn['Region'] for txn in valid_transactions})
    amounts = [txn['Quantity'] * txn['UnitPrice'] for txn in valid_transactions]

    # print("Available Regions:", regions)
    # print("Transaction Amount Range:",
    #       min(amounts) if amounts else 0,
    #       "to",
    #       max(amounts) if amounts else 0)

    # ---------- STEP 2: REGION FILTER ----------
    if region:
        before = len(valid_transactions)
        valid_transactions = [
            txn for txn in valid_transactions if txn['Region'] == region
        ]
        filter_summary['filtered_by_region'] = before - len(valid_transactions)

    # ---------- STEP 3: AMOUNT FILTER ----------
    if min_amount is not None or max_amount is not None:
        before = len(valid_transactions)
        filtered = []

        for txn in valid_transactions:
            amount = txn['Quantity'] * txn['UnitPrice']

            if min_amount is not None and amount < min_amount:
                continue
            if max_amount is not None and amount > max_amount:
                continue

            filtered.append(txn)

        valid_transactions = filtered
        filter_summary['filtered_by_amount'] = before - len(valid_transactions)

    # ---------- SUMMARY ----------
    filter_summary['invalid'] = invalid_count
    filter_summary['final_count'] = len(valid_transactions)

    return valid_transactions, invalid_count, filter_summary
