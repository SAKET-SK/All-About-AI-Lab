import pandas as pd
import numpy as np
import os
import time
import dotenv
import ast
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union
from sqlalchemy import create_engine, Engine

# Create an SQLite database
db_engine = create_engine("sqlite:///munder_difflin.db")

# List containing the different kinds of papers 
paper_supplies = [
    # Paper Types (priced per sheet unless specified)
    {"item_name": "A4 paper",                         "category": "paper",        "unit_price": 0.05},
    {"item_name": "Letter-sized paper",              "category": "paper",        "unit_price": 0.06},
    {"item_name": "Cardstock",                        "category": "paper",        "unit_price": 0.15},
    {"item_name": "Colored paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Glossy paper",                     "category": "paper",        "unit_price": 0.20},
    {"item_name": "Matte paper",                      "category": "paper",        "unit_price": 0.18},
    {"item_name": "Recycled paper",                   "category": "paper",        "unit_price": 0.08},
    {"item_name": "Eco-friendly paper",               "category": "paper",        "unit_price": 0.12},
    {"item_name": "Poster paper",                     "category": "paper",        "unit_price": 0.25},
    {"item_name": "Banner paper",                     "category": "paper",        "unit_price": 0.30},
    {"item_name": "Kraft paper",                      "category": "paper",        "unit_price": 0.10},
    {"item_name": "Construction paper",               "category": "paper",        "unit_price": 0.07},
    {"item_name": "Wrapping paper",                   "category": "paper",        "unit_price": 0.15},
    {"item_name": "Glitter paper",                    "category": "paper",        "unit_price": 0.22},
    {"item_name": "Decorative paper",                 "category": "paper",        "unit_price": 0.18},
    {"item_name": "Letterhead paper",                 "category": "paper",        "unit_price": 0.12},
    {"item_name": "Legal-size paper",                 "category": "paper",        "unit_price": 0.08},
    {"item_name": "Crepe paper",                      "category": "paper",        "unit_price": 0.05},
    {"item_name": "Photo paper",                      "category": "paper",        "unit_price": 0.25},
    {"item_name": "Uncoated paper",                   "category": "paper",        "unit_price": 0.06},
    {"item_name": "Butcher paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Heavyweight paper",                "category": "paper",        "unit_price": 0.20},
    {"item_name": "Standard copy paper",              "category": "paper",        "unit_price": 0.04},
    {"item_name": "Bright-colored paper",             "category": "paper",        "unit_price": 0.12},
    {"item_name": "Patterned paper",                  "category": "paper",        "unit_price": 0.15},

    # Product Types (priced per unit)
    {"item_name": "Paper plates",                     "category": "product",      "unit_price": 0.10},  # per plate
    {"item_name": "Paper cups",                       "category": "product",      "unit_price": 0.08},  # per cup
    {"item_name": "Paper napkins",                    "category": "product",      "unit_price": 0.02},  # per napkin
    {"item_name": "Disposable cups",                  "category": "product",      "unit_price": 0.10},  # per cup
    {"item_name": "Table covers",                     "category": "product",      "unit_price": 1.50},  # per cover
    {"item_name": "Envelopes",                        "category": "product",      "unit_price": 0.05},  # per envelope
    {"item_name": "Sticky notes",                     "category": "product",      "unit_price": 0.03},  # per sheet
    {"item_name": "Notepads",                         "category": "product",      "unit_price": 2.00},  # per pad
    {"item_name": "Invitation cards",                 "category": "product",      "unit_price": 0.50},  # per card
    {"item_name": "Flyers",                           "category": "product",      "unit_price": 0.15},  # per flyer
    {"item_name": "Party streamers",                  "category": "product",      "unit_price": 0.05},  # per roll
    {"item_name": "Decorative adhesive tape (washi tape)", "category": "product", "unit_price": 0.20},  # per roll
    {"item_name": "Paper party bags",                 "category": "product",      "unit_price": 0.25},  # per bag
    {"item_name": "Name tags with lanyards",          "category": "product",      "unit_price": 0.75},  # per tag
    {"item_name": "Presentation folders",             "category": "product",      "unit_price": 0.50},  # per folder

    # Large-format items (priced per unit)
    {"item_name": "Large poster paper (24x36 inches)", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},

    # Specialty papers
    {"item_name": "100 lb cover stock",               "category": "specialty",    "unit_price": 0.50},
    {"item_name": "80 lb text paper",                 "category": "specialty",    "unit_price": 0.40},
    {"item_name": "250 gsm cardstock",                "category": "specialty",    "unit_price": 0.30},
    {"item_name": "220 gsm poster paper",             "category": "specialty",    "unit_price": 0.35},
]

# Given below are some utility functions you can use to implement your multi-agent system

def generate_sample_inventory(paper_supplies: list, coverage: float = 0.4, seed: int = 137) -> pd.DataFrame:
    """
    Generate inventory for exactly a specified percentage of items from the full paper supply list.

    This function randomly selects exactly `coverage` × N items from the `paper_supplies` list,
    and assigns each selected item:
    - a random stock quantity between 200 and 800,
    - a minimum stock level between 50 and 150.

    The random seed ensures reproducibility of selection and stock levels.

    Args:
        paper_supplies (list): A list of dictionaries, each representing a paper item with
                               keys 'item_name', 'category', and 'unit_price'.
        coverage (float, optional): Fraction of items to include in the inventory (default is 0.4, or 40%).
        seed (int, optional): Random seed for reproducibility (default is 137).

    Returns:
        pd.DataFrame: A DataFrame with the selected items and assigned inventory values, including:
                      - item_name
                      - category
                      - unit_price
                      - current_stock
                      - min_stock_level
    """
    # Ensure reproducible random output
    np.random.seed(seed)

    # Calculate number of items to include based on coverage
    num_items = int(len(paper_supplies) * coverage)

    # Randomly select item indices without replacement
    selected_indices = np.random.choice(
        range(len(paper_supplies)),
        size=num_items,
        replace=False
    )

    # Extract selected items from paper_supplies list
    selected_items = [paper_supplies[i] for i in selected_indices]

    # Construct inventory records
    inventory = []
    for item in selected_items:
        inventory.append({
            "item_name": item["item_name"],
            "category": item["category"],
            "unit_price": item["unit_price"],
            "current_stock": np.random.randint(200, 800),  # Realistic stock range
            "min_stock_level": np.random.randint(50, 150)  # Reasonable threshold for reordering
        })

    # Return inventory as a pandas DataFrame
    return pd.DataFrame(inventory)

def init_database(db_engine: Engine, seed: int = 137) -> Engine:    
    """
    Set up the Munder Difflin database with all required tables and initial records.

    This function performs the following tasks:
    - Creates the 'transactions' table for logging stock orders and sales
    - Loads customer inquiries from 'quote_requests.csv' into a 'quote_requests' table
    - Loads previous quotes from 'quotes.csv' into a 'quotes' table, extracting useful metadata
    - Generates a random subset of paper inventory using `generate_sample_inventory`
    - Inserts initial financial records including available cash and starting stock levels

    Args:
        db_engine (Engine): A SQLAlchemy engine connected to the SQLite database.
        seed (int, optional): A random seed used to control reproducibility of inventory stock levels.
                              Default is 137.

    Returns:
        Engine: The same SQLAlchemy engine, after initializing all necessary tables and records.

    Raises:
        Exception: If an error occurs during setup, the exception is printed and raised.
    """
    try:
        # ----------------------------
        # 1. Create an empty 'transactions' table schema
        # ----------------------------
        transactions_schema = pd.DataFrame({
            "id": [],
            "item_name": [],
            "transaction_type": [],  # 'stock_orders' or 'sales'
            "units": [],             # Quantity involved
            "price": [],             # Total price for the transaction
            "transaction_date": [],  # ISO-formatted date
        })
        transactions_schema.to_sql("transactions", db_engine, if_exists="replace", index=False)

        # Set a consistent starting date
        initial_date = datetime(2025, 1, 1).isoformat()

        # ----------------------------
        # 2. Load and initialize 'quote_requests' table
        # ----------------------------
        quote_requests_df = pd.read_csv("quote_requests.csv")
        quote_requests_df["id"] = range(1, len(quote_requests_df) + 1)
        quote_requests_df.to_sql("quote_requests", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 3. Load and transform 'quotes' table
        # ----------------------------
        quotes_df = pd.read_csv("quotes.csv")
        quotes_df["request_id"] = range(1, len(quotes_df) + 1)
        quotes_df["order_date"] = initial_date

        # Unpack metadata fields (job_type, order_size, event_type) if present
        if "request_metadata" in quotes_df.columns:
            quotes_df["request_metadata"] = quotes_df["request_metadata"].apply(
                lambda x: ast.literal_eval(x) if isinstance(x, str) else x
            )
            quotes_df["job_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("job_type", ""))
            quotes_df["order_size"] = quotes_df["request_metadata"].apply(lambda x: x.get("order_size", ""))
            quotes_df["event_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("event_type", ""))

        # Retain only relevant columns
        quotes_df = quotes_df[[
            "request_id",
            "total_amount",
            "quote_explanation",
            "order_date",
            "job_type",
            "order_size",
            "event_type"
        ]]
        quotes_df.to_sql("quotes", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 4. Generate inventory and seed stock
        # ----------------------------
        inventory_df = generate_sample_inventory(paper_supplies, seed=seed)

        # Seed initial transactions
        initial_transactions = []

        # Add a starting cash balance via a dummy sales transaction
        initial_transactions.append({
            "item_name": None,
            "transaction_type": "sales",
            "units": None,
            "price": 50000.0,
            "transaction_date": initial_date,
        })

        # Add one stock order transaction per inventory item
        for _, item in inventory_df.iterrows():
            initial_transactions.append({
                "item_name": item["item_name"],
                "transaction_type": "stock_orders",
                "units": item["current_stock"],
                "price": item["current_stock"] * item["unit_price"],
                "transaction_date": initial_date,
            })

        # Commit transactions to database
        pd.DataFrame(initial_transactions).to_sql("transactions", db_engine, if_exists="append", index=False)

        # Save the inventory reference table
        inventory_df.to_sql("inventory", db_engine, if_exists="replace", index=False)

        return db_engine

    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

def create_transaction(
    item_name: str,
    transaction_type: str,
    quantity: int,
    price: float,
    date: Union[str, datetime],
) -> int:
    """
    This function records a transaction of type 'stock_orders' or 'sales' with a specified
    item name, quantity, total price, and transaction date into the 'transactions' table of the database.

    Args:
        item_name (str): The name of the item involved in the transaction.
        transaction_type (str): Either 'stock_orders' or 'sales'.
        quantity (int): Number of units involved in the transaction.
        price (float): Total price of the transaction.
        date (str or datetime): Date of the transaction in ISO 8601 format.

    Returns:
        int: The ID of the newly inserted transaction.

    Raises:
        ValueError: If `transaction_type` is not 'stock_orders' or 'sales'.
        Exception: For other database or execution errors.
    """
    try:
        # Convert datetime to ISO string if necessary
        date_str = date.isoformat() if isinstance(date, datetime) else date

        # Validate transaction type
        if transaction_type not in {"stock_orders", "sales"}:
            raise ValueError("Transaction type must be 'stock_orders' or 'sales'")

        # Prepare transaction record as a single-row DataFrame
        transaction = pd.DataFrame([{
            "item_name": item_name,
            "transaction_type": transaction_type,
            "units": quantity,
            "price": price,
            "transaction_date": date_str,
        }])

        # Insert the record into the database
        transaction.to_sql("transactions", db_engine, if_exists="append", index=False)

        # Fetch and return the ID of the inserted row
        result = pd.read_sql("SELECT last_insert_rowid() as id", db_engine)
        return int(result.iloc[0]["id"])

    except Exception as e:
        print(f"Error creating transaction: {e}")
        raise

def get_all_inventory(as_of_date: str) -> Dict[str, int]:
    """
    Retrieve a snapshot of available inventory as of a specific date.

    This function calculates the net quantity of each item by summing 
    all stock orders and subtracting all sales up to and including the given date.

    Only items with positive stock are included in the result.

    Args:
        as_of_date (str): ISO-formatted date string (YYYY-MM-DD) representing the inventory cutoff.

    Returns:
        Dict[str, int]: A dictionary mapping item names to their current stock levels.
    """
    # SQL query to compute stock levels per item as of the given date
    query = """
        SELECT
            item_name,
            SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END) as stock
        FROM transactions
        WHERE item_name IS NOT NULL
        AND transaction_date <= :as_of_date
        GROUP BY item_name
        HAVING stock > 0
    """

    # Execute the query with the date parameter
    result = pd.read_sql(query, db_engine, params={"as_of_date": as_of_date})

    # Convert the result into a dictionary {item_name: stock}
    return dict(zip(result["item_name"], result["stock"]))

def get_stock_level(item_name: str, as_of_date: Union[str, datetime]) -> pd.DataFrame:
    """
    Retrieve the stock level of a specific item as of a given date.

    This function calculates the net stock by summing all 'stock_orders' and 
    subtracting all 'sales' transactions for the specified item up to the given date.

    Args:
        item_name (str): The name of the item to look up.
        as_of_date (str or datetime): The cutoff date (inclusive) for calculating stock.

    Returns:
        pd.DataFrame: A single-row DataFrame with columns 'item_name' and 'current_stock'.
    """
    # Convert date to ISO string format if it's a datetime object
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # SQL query to compute net stock level for the item
    stock_query = """
        SELECT
            item_name,
            COALESCE(SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END), 0) AS current_stock
        FROM transactions
        WHERE item_name = :item_name
        AND transaction_date <= :as_of_date
    """

    # Execute query and return result as a DataFrame
    return pd.read_sql(
        stock_query,
        db_engine,
        params={"item_name": item_name, "as_of_date": as_of_date},
    )

def get_supplier_delivery_date(input_date_str: str, quantity: int) -> str:
    """
    Estimate the supplier delivery date based on the requested order quantity and a starting date.

    Delivery lead time increases with order size:
        - ≤10 units: same day
        - 11–100 units: 1 day
        - 101–1000 units: 4 days
        - >1000 units: 7 days

    Args:
        input_date_str (str): The starting date in ISO format (YYYY-MM-DD).
        quantity (int): The number of units in the order.

    Returns:
        str: Estimated delivery date in ISO format (YYYY-MM-DD).
    """
    # Debug log (comment out in production if needed)
    print(f"FUNC (get_supplier_delivery_date): Calculating for qty {quantity} from date string '{input_date_str}'")

    # Attempt to parse the input date
    try:
        input_date_dt = datetime.fromisoformat(input_date_str.split("T")[0])
    except (ValueError, TypeError):
        # Fallback to current date on format error
        print(f"WARN (get_supplier_delivery_date): Invalid date format '{input_date_str}', using today as base.")
        input_date_dt = datetime.now()

    # Determine delivery delay based on quantity
    if quantity <= 10:
        days = 0
    elif quantity <= 100:
        days = 1
    elif quantity <= 1000:
        days = 4
    else:
        days = 7

    # Add delivery days to the starting date
    delivery_date_dt = input_date_dt + timedelta(days=days)

    # Return formatted delivery date
    return delivery_date_dt.strftime("%Y-%m-%d")

def get_cash_balance(as_of_date: Union[str, datetime]) -> float:
    """
    Calculate the current cash balance as of a specified date.

    The balance is computed by subtracting total stock purchase costs ('stock_orders')
    from total revenue ('sales') recorded in the transactions table up to the given date.

    Args:
        as_of_date (str or datetime): The cutoff date (inclusive) in ISO format or as a datetime object.

    Returns:
        float: Net cash balance as of the given date. Returns 0.0 if no transactions exist or an error occurs.
    """
    try:
        # Convert date to ISO format if it's a datetime object
        if isinstance(as_of_date, datetime):
            as_of_date = as_of_date.isoformat()

        # Query all transactions on or before the specified date
        transactions = pd.read_sql(
            "SELECT * FROM transactions WHERE transaction_date <= :as_of_date",
            db_engine,
            params={"as_of_date": as_of_date},
        )

        # Compute the difference between sales and stock purchases
        if not transactions.empty:
            total_sales = transactions.loc[transactions["transaction_type"] == "sales", "price"].sum()
            total_purchases = transactions.loc[transactions["transaction_type"] == "stock_orders", "price"].sum()
            return float(total_sales - total_purchases)

        return 0.0

    except Exception as e:
        print(f"Error getting cash balance: {e}")
        return 0.0


def generate_financial_report(as_of_date: Union[str, datetime]) -> Dict:
    """
    Generate a complete financial report for the company as of a specific date.

    This includes:
    - Cash balance
    - Inventory valuation
    - Combined asset total
    - Itemized inventory breakdown
    - Top 5 best-selling products

    Args:
        as_of_date (str or datetime): The date (inclusive) for which to generate the report.

    Returns:
        Dict: A dictionary containing the financial report fields:
            - 'as_of_date': The date of the report
            - 'cash_balance': Total cash available
            - 'inventory_value': Total value of inventory
            - 'total_assets': Combined cash and inventory value
            - 'inventory_summary': List of items with stock and valuation details
            - 'top_selling_products': List of top 5 products by revenue
    """
    # Normalize date input
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # Get current cash balance
    cash = get_cash_balance(as_of_date)

    # Get current inventory snapshot
    inventory_df = pd.read_sql("SELECT * FROM inventory", db_engine)
    inventory_value = 0.0
    inventory_summary = []

    # Compute total inventory value and summary by item
    for _, item in inventory_df.iterrows():
        stock_info = get_stock_level(item["item_name"], as_of_date)
        stock = stock_info["current_stock"].iloc[0]
        item_value = stock * item["unit_price"]
        inventory_value += item_value

        inventory_summary.append({
            "item_name": item["item_name"],
            "stock": stock,
            "unit_price": item["unit_price"],
            "value": item_value,
        })

    # Identify top-selling products by revenue
    top_sales_query = """
        SELECT item_name, SUM(units) as total_units, SUM(price) as total_revenue
        FROM transactions
        WHERE transaction_type = 'sales' AND transaction_date <= :date
        GROUP BY item_name
        ORDER BY total_revenue DESC
        LIMIT 5
    """
    top_sales = pd.read_sql(top_sales_query, db_engine, params={"date": as_of_date})
    top_selling_products = top_sales.to_dict(orient="records")

    return {
        "as_of_date": as_of_date,
        "cash_balance": cash,
        "inventory_value": inventory_value,
        "total_assets": cash + inventory_value,
        "inventory_summary": inventory_summary,
        "top_selling_products": top_selling_products,
    }


def search_quote_history(search_terms: List[str], limit: int = 5) -> List[Dict]:
    """
    Retrieve a list of historical quotes that match any of the provided search terms.

    The function searches both the original customer request (from `quote_requests`) and
    the explanation for the quote (from `quotes`) for each keyword. Results are sorted by
    most recent order date and limited by the `limit` parameter.

    Args:
        search_terms (List[str]): List of terms to match against customer requests and explanations.
        limit (int, optional): Maximum number of quote records to return. Default is 5.

    Returns:
        List[Dict]: A list of matching quotes, each represented as a dictionary with fields:
            - original_request
            - total_amount
            - quote_explanation
            - job_type
            - order_size
            - event_type
            - order_date
    """
    conditions = []
    params = {}

    # Build SQL WHERE clause using LIKE filters for each search term
    for i, term in enumerate(search_terms):
        param_name = f"term_{i}"
        conditions.append(
            f"(LOWER(qr.response) LIKE :{param_name} OR "
            f"LOWER(q.quote_explanation) LIKE :{param_name})"
        )
        params[param_name] = f"%{term.lower()}%"

    # Combine conditions; fallback to always-true if no terms provided
    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Final SQL query to join quotes with quote_requests
    query = f"""
        SELECT
            qr.response AS original_request,
            q.total_amount,
            q.quote_explanation,
            q.job_type,
            q.order_size,
            q.event_type,
            q.order_date
        FROM quotes q
        JOIN quote_requests qr ON q.request_id = qr.id
        WHERE {where_clause}
        ORDER BY q.order_date DESC
        LIMIT {limit}
    """

    # Execute parameterized query
    with db_engine.connect() as conn:
        result = conn.execute(text(query), params)
        return [dict(row._mapping) for row in result]

########################
########################
########################
# YOUR MULTI AGENT STARTS HERE
########################
########################
########################

"""
Beaver's Choice Paper Company - Multi-Agent Quoting & Ordering System
=====================================================================

Framework : smolagents (ToolCallingAgent + managed_agents)
Agents    : 5 (the allowed maximum)

    1. Orchestrator      - reads the customer request, delegates, writes the final reply
    2. Inventory Agent   - stock checks, supplier lead times, proactive restocking
    3. Quoting Agent     - quote history lookup, bulk-discount pricing
    4. Sales Agent       - cash check, order finalisation (the only agent that records sales)
    5. Business Advisor  - end-of-run financial analysis and recommendations

WHERE TO FIND EVERYTHING IN THIS FILE
    Tools (smolagents @tool) : check_item_availability, get_inventory_overview, restock_low_inventory,
                               lookup_quote_history, calculate_quote, check_cash_position,
                               process_order, get_financial_report
    Agents (ToolCallingAgent): built in build_agent_team() -> inventory_agent, quoting_agent,
                               sales_agent, business_advisor, orchestrator (managed_agents=[...])
    Evaluation               : run_test_scenarios() calls handle_customer_request() -> orchestrator.run()
                               for every row of quote_requests_sample.csv and writes test_results.csv
    Helper functions used    : create_transaction, get_all_inventory, get_stock_level,
                               get_supplier_delivery_date, get_cash_balance,
                               generate_financial_report, search_quote_history

Design principle: every business rule (name matching, discount tiers, cash
reserve, delivery feasibility) lives in plain, deterministic Python functions.
The LLM agents decide WHICH tool to call and write the customer-facing
explanation, but they never do arithmetic or invent prices.
"""

import json
import re
import difflib

# ---------------------------------------------------------------------------
# 1. CONFIGURATION
# ---------------------------------------------------------------------------

dotenv.load_dotenv()

MODEL_ID = "gpt-4o-mini"                                  # budget-friendly model
API_BASE = "https://openai.vocareum.com/v1"               # Vocareum OpenAI proxy

# Business rules (documented in the report)
WHOLESALE_COST_FACTOR = 0.60      # supplier charges 60% of the catalogue unit price
RESTOCK_TARGET_MULTIPLIER = 2     # proactive restock tops items up to 2x their minimum level
MAX_CASH_SHARE_PER_ORDER = 0.50   # one order may commit at most 50% of cash to supplier purchases
MAX_CASH_SHARE_PER_RESTOCK = 0.30 # proactive restocking may commit at most 30% of cash per run
SHIPPING_DAYS_TO_CUSTOMER = 1     # days from "goods on hand" to customer delivery
SHEETS_PER_REAM = 500

# Bulk-discount tiers: (minimum total units in the order, discount rate)
DISCOUNT_TIERS = [(5000, 0.15), (1000, 0.12), (500, 0.10), (100, 0.05), (0, 0.0)]

# Catalogue lookup keyed by exact item name
CATALOG: Dict[str, Dict] = {item["item_name"]: item for item in paper_supplies}

# Audit trail of every order decision, used to enrich test_results.csv
ORDER_LOG: List[Dict] = []


# ---------------------------------------------------------------------------
# 2. DETERMINISTIC HELPERS (no LLM involved)
# ---------------------------------------------------------------------------

_SYNONYMS = {
    "colorful": "colored", "colourful": "colored", "coloured": "colored",
    "color": "colored", "colors": "colored", "colour": "colored",
    "printer": "copy", "printing": "copy", "board": "poster", "boards": "poster",
}
_STOPWORDS = {
    "sheet", "sheets", "of", "in", "a", "an", "the", "and", "for", "with", "high",
    "quality", "various", "assorted", "white", "sturdy", "size", "sized", "roll",
    "rolls", "ream", "reams", "pack", "packet", "packets", "box", "boxes",
    "biodegradable", "paper", "inch", "inches", "heavy", "type", "lb",
}
_UNSUPPORTED_SIZES = {"a0", "a1", "a2", "a3", "a5", "a6", "b4", "b5"}
_WEAK_TOKENS = {"colored", "a4"}   # modifiers that should not outweigh the product noun


def _normalise_tokens(text_value: str) -> List[str]:
    """Lower-case, strip punctuation, apply synonyms and naive singularisation."""
    text_value = text_value.lower()
    # "in various/assorted colors" is a modifier, not a product type
    text_value = re.sub(r"\(?\b(in )?(various|assorted|multiple)( \w+)? colou?rs?\b\)?", " ", text_value)
    text_value = re.sub(r"24\"?\s*x\s*36\"?", "24x36", text_value)
    text_value = re.sub(r"[^a-z0-9x\. ]", " ", text_value)
    tokens = []
    for token in text_value.split():
        token = _SYNONYMS.get(token, token)
        if token.endswith("s") and not token.endswith("ss") and len(token) > 3:
            token = token[:-1]
        tokens.append(_SYNONYMS.get(token, token))
    return tokens


def _distinctive_tokens(tokens: List[str]) -> List[str]:
    """Keep only tokens that help tell products apart (drop filler and bare numbers)."""
    distinctive = []
    for token in tokens:
        if token in _STOPWORDS or re.fullmatch(r"[\d\.]+", token) or token in distinctive:
            continue
        distinctive.append(token)
    return distinctive


def _token_weight(token: str) -> float:
    return 0.5 if token in _WEAK_TOKENS else 1.0


def resolve_catalog_item(description: str) -> Dict:
    """
    Map a free-text product description (e.g. 'A4 glossy paper') to an exact catalogue item.

    Returns a dict with 'item_name' (or None) and, when no match is found, a
    customer-safe 'reason'.  Unsupported paper sizes (A3, A5, ...) are rejected on
    purpose: the catalogue only lists a single size per paper type.
    """
    query_tokens = _distinctive_tokens(_normalise_tokens(description))
    if not query_tokens:
        return {"item_name": None, "reason": "the item description was not specific enough to identify a product"}
    if any(token in _UNSUPPORTED_SIZES for token in query_tokens):
        return {"item_name": None, "reason": "that paper size is not part of our current catalogue"}

    # The head noun is the last non-size word ("glossy" in "glossy A4 paper")
    head_candidates = [t for t in query_tokens if t != "a4"] or query_tokens
    head_token = head_candidates[-1]

    best_score, best_name = 0.0, None
    for item_name in CATALOG:
        item_tokens = _distinctive_tokens(_normalise_tokens(item_name))
        overlap = [t for t in query_tokens if t in item_tokens]
        if not overlap:
            continue
        query_weight = sum(_token_weight(t) + (0.5 if t == head_token else 0) for t in query_tokens)
        overlap_weight = sum(_token_weight(t) + (0.5 if t == head_token else 0) for t in overlap)
        item_weight = sum(_token_weight(t) for t in item_tokens)
        item_overlap_weight = sum(_token_weight(t) for t in overlap)
        score = overlap_weight / query_weight + item_overlap_weight / item_weight
        if "24x36" in query_tokens and "24x36" in item_tokens:
            score += 1.0
        if score > best_score + 1e-9:          # strict '>' keeps catalogue order on ties
            best_score, best_name = score, item_name

    if best_name is None or best_score < 1.0:
        return {"item_name": None, "reason": "this product is not part of our current catalogue"}
    return {"item_name": best_name, "reason": ""}


def _to_iso_date(value: Union[str, datetime, None]) -> str:
    """Normalise many date spellings to YYYY-MM-DD ('' when unparseable)."""
    if value is None or value == "":
        return ""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    parsed = pd.to_datetime(str(value), errors="coerce")
    return "" if pd.isna(parsed) else parsed.strftime("%Y-%m-%d")


def _parse_order_lines(order_lines: Union[list, str]) -> List[Dict]:
    """
    Accept a list (or JSON string) of {'description': str, 'quantity': int} and return
    clean dicts.  Tolerates the alternative keys 'item' / 'item_name' / 'qty'.
    """
    if isinstance(order_lines, str):
        try:
            order_lines = json.loads(order_lines)
        except json.JSONDecodeError:
            return []
    cleaned = []
    for line in order_lines or []:
        if not isinstance(line, dict):
            continue
        description = line.get("description") or line.get("item_name") or line.get("item") or ""
        try:
            quantity = int(float(line.get("quantity", line.get("qty", 0))))
        except (TypeError, ValueError):
            quantity = 0
        cleaned.append({"description": str(description), "quantity": quantity})
    return cleaned


def current_stock(item_name: str, as_of_date: str) -> int:
    """Units on hand for one item (wraps get_stock_level)."""
    stock_df = get_stock_level(item_name, as_of_date)
    return int(stock_df["current_stock"].iloc[0])


def bulk_discount_rate(total_units: int) -> float:
    """Return the bulk-discount rate for an order with `total_units` units."""
    for minimum_units, rate in DISCOUNT_TIERS:
        if total_units >= minimum_units:
            return rate
    return 0.0


def supplier_cost(item_name: str, units: int) -> float:
    """What the supplier charges us for `units` of `item_name`."""
    return round(CATALOG[item_name]["unit_price"] * WHOLESALE_COST_FACTOR * units, 2)


def customer_delivery_date(request_date: str, shortfall_units: int) -> str:
    """
    Date the customer receives a line.  In-stock lines ship after SHIPPING_DAYS_TO_CUSTOMER;
    lines needing a supplier restock wait for get_supplier_delivery_date first.
    """
    if shortfall_units > 0:
        goods_on_hand = get_supplier_delivery_date(request_date, shortfall_units)
    else:
        goods_on_hand = request_date
    arrival = datetime.fromisoformat(goods_on_hand) + timedelta(days=SHIPPING_DAYS_TO_CUSTOMER)
    return arrival.strftime("%Y-%m-%d")


def assess_line(description: str, quantity: int, request_date: str, deadline: str,
                cash_available_for_restock: float) -> Dict:
    """
    Decide whether ONE order line can be fulfilled.  Read-only: nothing is written.

    Checks, in order: catalogue match -> valid quantity -> stock on hand ->
    supplier lead time vs. the customer's deadline -> cash available for the restock.
    """
    assessment = {"description": description, "quantity": quantity, "item_name": None,
                  "feasible": False, "stock_on_hand": 0, "shortfall": 0,
                  "restock_cost": 0.0, "delivery_date": "", "reason": ""}

    match = resolve_catalog_item(description)
    if match["item_name"] is None:
        assessment["reason"] = match["reason"]
        return assessment
    item_name = match["item_name"]
    assessment["item_name"] = item_name

    if quantity <= 0:
        assessment["reason"] = "the requested quantity was missing or invalid"
        return assessment

    stock = current_stock(item_name, request_date)
    shortfall = max(0, quantity - stock)
    delivery_date = customer_delivery_date(request_date, shortfall)
    assessment.update({"stock_on_hand": stock, "shortfall": shortfall, "delivery_date": delivery_date})

    if deadline and delivery_date > deadline:
        assessment["reason"] = (f"our supplier cannot restock this quantity in time; the earliest "
                                f"delivery would be {delivery_date}, after your requested date of {deadline}")
        return assessment

    restock_cost = supplier_cost(item_name, shortfall) if shortfall else 0.0
    if restock_cost > cash_available_for_restock:
        assessment["reason"] = "this quantity is larger than we can responsibly source for a single order right now"
        return assessment

    assessment.update({"feasible": True, "restock_cost": restock_cost})
    return assessment


def price_lines(feasible_lines: List[Dict]) -> Dict:
    """Apply list prices and the bulk-discount tier to a set of feasible lines."""
    total_units = sum(line["quantity"] for line in feasible_lines)
    discount_rate = bulk_discount_rate(total_units)
    priced = []
    for line in feasible_lines:
        list_subtotal = CATALOG[line["item_name"]]["unit_price"] * line["quantity"]
        priced.append({**line,
                       "unit_price": CATALOG[line["item_name"]]["unit_price"],
                       "list_subtotal": round(list_subtotal, 2),
                       "final_subtotal": round(list_subtotal * (1 - discount_rate), 2)})
    return {"total_units": total_units,
            "discount_rate": discount_rate,
            "list_total": round(sum(l["list_subtotal"] for l in priced), 2),
            "final_total": round(sum(l["final_subtotal"] for l in priced), 2),
            "lines": priced}


# ---------------------------------------------------------------------------
# 3. TOOLS  (smolagents @tool functions, grouped by the agent that owns them)
# ---------------------------------------------------------------------------
from smolagents import ToolCallingAgent, OpenAIServerModel, tool

# Tools for inventory agent
# ---- Inventory Agent tools -------------------------------------------------

@tool
def check_item_availability(description: str, quantity: int, request_date: str, delivery_deadline: str = "") -> str:
    """
    Check whether ONE requested item can be supplied: catalogue match, stock on hand,
    and (if stock is short) whether the supplier can restock before the deadline.

    Args:
        description: Customer's wording for the item, e.g. 'A4 glossy paper'.
        quantity: Units requested (1 ream = 500 sheets; boxes/packets/rolls without a stated pack size = 1 unit each).
        request_date: Date of the request, YYYY-MM-DD.
        delivery_deadline: Customer's required delivery date, YYYY-MM-DD, or empty if none was given.
    """
    request_date = _to_iso_date(request_date)
    deadline = _to_iso_date(delivery_deadline)
    cash = get_cash_balance(request_date)
    result = assess_line(description, int(quantity), request_date, deadline, cash * MAX_CASH_SHARE_PER_ORDER)
    # restock_cost is internal and must not reach customer-facing text
    result.pop("restock_cost", None)
    return json.dumps(result)


@tool
def get_inventory_overview(request_date: str) -> str:
    """
    Return a snapshot of every item currently in stock (item name -> units).

    Args:
        request_date: Snapshot date, YYYY-MM-DD.
    """
    snapshot = get_all_inventory(_to_iso_date(request_date))
    return json.dumps({name: int(units) for name, units in snapshot.items()})


@tool
def restock_low_inventory(request_date: str) -> str:
    """
    Proactive reorder: for every stocked item below its minimum level, order enough from
    the supplier to reach twice the minimum, as long as cash allows.  Writes 'stock_orders'.

    Args:
        request_date: Date the reorder is placed, YYYY-MM-DD.
    """
    request_date = _to_iso_date(request_date)
    inventory_df = pd.read_sql("SELECT item_name, min_stock_level FROM inventory", db_engine)
    snapshot = get_all_inventory(request_date)
    budget = get_cash_balance(request_date) * MAX_CASH_SHARE_PER_RESTOCK
    reorders, skipped = [], []

    for _, row in inventory_df.iterrows():
        item_name, minimum = row["item_name"], int(row["min_stock_level"])
        stock = int(snapshot.get(item_name, 0))
        if stock >= minimum:
            continue
        order_units = minimum * RESTOCK_TARGET_MULTIPLIER - stock
        cost = supplier_cost(item_name, order_units)
        if cost > budget:
            skipped.append({"item_name": item_name, "reason": "insufficient cash budget for restock"})
            continue
        create_transaction(item_name, "stock_orders", order_units, cost, request_date)
        budget -= cost
        reorders.append({"item_name": item_name, "units_ordered": order_units,
                         "expected_arrival": get_supplier_delivery_date(request_date, order_units)})
    return json.dumps({"reorders_placed": reorders, "reorders_skipped": skipped})


# Tools for quoting agent
# ---- Quoting Agent tools ---------------------------------------------------

@tool
def lookup_quote_history(keywords: list) -> str:
    """
    Find similar past quotes to anchor pricing and wording.

    Args:
        keywords: One to three short search terms, e.g. ['cardstock', 'ceremony'].
    """
    seen, matches = set(), []
    for keyword in (keywords or [])[:3]:
        # search_quote_history ANDs its terms, so query one keyword at a time and merge
        for quote in search_quote_history([str(keyword)], limit=3):
            key = (quote["original_request"], quote["total_amount"])
            if key not in seen:
                seen.add(key)
                matches.append({"job_type": quote["job_type"], "event_type": quote["event_type"],
                                "order_size": quote["order_size"], "past_total": quote["total_amount"],
                                "past_explanation": str(quote["quote_explanation"])[:200]})
    return json.dumps(matches[:5])


@tool
def calculate_quote(order_lines: list, request_date: str, delivery_deadline: str = "") -> str:
    """
    Build an itemised quote with the bulk discount applied.  Lines the company cannot supply
    are listed separately with a customer-safe reason.  Nothing is recorded in the database.

    Args:
        order_lines: List of objects like {"description": "A4 glossy paper", "quantity": 200}.
        request_date: Date of the request, YYYY-MM-DD.
        delivery_deadline: Customer's required delivery date, YYYY-MM-DD, or empty.
    """
    request_date = _to_iso_date(request_date)
    deadline = _to_iso_date(delivery_deadline)
    lines = _parse_order_lines(order_lines)
    cash = get_cash_balance(request_date)

    feasible, unavailable = [], []
    remaining_budget = cash * MAX_CASH_SHARE_PER_ORDER
    for line in lines:
        assessment = assess_line(line["description"], line["quantity"], request_date, deadline, remaining_budget)
        if assessment["feasible"]:
            remaining_budget -= assessment["restock_cost"]
            feasible.append(assessment)
        else:
            unavailable.append({"description": line["description"], "reason": assessment["reason"]})

    pricing = price_lines(feasible) if feasible else {"total_units": 0, "discount_rate": 0.0,
                                                      "list_total": 0.0, "final_total": 0.0, "lines": []}
    quote_lines = [{"item": l["item_name"], "quantity": l["quantity"], "unit_price": l["unit_price"],
                    "line_total_after_discount": l["final_subtotal"], "delivery_date": l["delivery_date"]}
                   for l in pricing["lines"]]
    return json.dumps({
        "quote_lines": quote_lines,
        "bulk_discount_percent": round(pricing["discount_rate"] * 100),
        "total_units": pricing["total_units"],
        "list_total": pricing["list_total"],
        "quote_total": pricing["final_total"],
        "cannot_supply": unavailable,
        "discount_rule": "5% from 100 units, 10% from 500, 12% from 1,000, 15% from 5,000 (total units in the order)",
    })


# Tools for ordering / sales agent
# ---- Sales Agent tools -----------------------------------------------------

@tool
def check_cash_position(request_date: str) -> str:
    """
    Report the company's cash balance and whether it is healthy enough to take on large orders.

    Args:
        request_date: Date to evaluate, YYYY-MM-DD.
    """
    cash = get_cash_balance(_to_iso_date(request_date))
    return json.dumps({"cash_balance": round(cash, 2), "healthy_for_large_orders": cash > 5000})


@tool
def process_order(order_lines: list, request_date: str, delivery_deadline: str = "") -> str:
    """
    Finalise an order.  Each line is fulfilled only if it is in the catalogue and stock (or a
    supplier restock) can meet the deadline within the cash limits.  For fulfilled lines this
    records any supplier purchase ('stock_orders') and the customer sale ('sales').
    Lines that cannot be fulfilled are declined with a reason; the rest still go through.

    Args:
        order_lines: List of objects like {"description": "A4 glossy paper", "quantity": 200}.
        request_date: Date of the request, YYYY-MM-DD.
        delivery_deadline: Customer's required delivery date, YYYY-MM-DD, or empty.
    """
    request_date = _to_iso_date(request_date)
    deadline = _to_iso_date(delivery_deadline)
    lines = _parse_order_lines(order_lines)

    # 1) Assess every line first (read-only) so the whole decision is consistent
    remaining_budget = get_cash_balance(request_date) * MAX_CASH_SHARE_PER_ORDER
    feasible, declined = [], []
    for line in lines:
        assessment = assess_line(line["description"], line["quantity"], request_date, deadline, remaining_budget)
        if assessment["feasible"]:
            remaining_budget -= assessment["restock_cost"]
            feasible.append(assessment)
        else:
            declined.append({"description": line["description"], "reason": assessment["reason"]})

    # 2) Nothing feasible -> decline the whole order
    if not feasible:
        outcome = {"status": "declined", "fulfilled_lines": [], "declined_lines": declined,
                   "order_total": 0.0, "delivery_date": ""}
        ORDER_LOG.append({**outcome, "request_date": request_date})
        return json.dumps(outcome)

    # 3) Price the feasible lines, then write the transactions
    pricing = price_lines(feasible)
    for line in pricing["lines"]:
        if line["shortfall"] > 0:
            create_transaction(line["item_name"], "stock_orders", line["shortfall"], line["restock_cost"], request_date)
        create_transaction(line["item_name"], "sales", line["quantity"], line["final_subtotal"], request_date)

    outcome = {
        "status": "fulfilled" if not declined else "partially_fulfilled",
        "fulfilled_lines": [{"item": l["item_name"], "quantity": l["quantity"],
                             "line_total_after_discount": l["final_subtotal"],
                             "delivery_date": l["delivery_date"]} for l in pricing["lines"]],
        "declined_lines": declined,
        "bulk_discount_percent": round(pricing["discount_rate"] * 100),
        "order_total": pricing["final_total"],
        "delivery_date": max(l["delivery_date"] for l in pricing["lines"]),
    }
    ORDER_LOG.append({**outcome, "request_date": request_date})
    return json.dumps(outcome)


# Tools for business advisor agent
# ---- Business Advisor tools ------------------------------------------------

@tool
def get_financial_report(as_of_date: str) -> str:
    """
    Return the company's financial report: cash, inventory value, total assets,
    top-selling products and the lowest-stock items.

    Args:
        as_of_date: Report date, YYYY-MM-DD.
    """
    report = generate_financial_report(_to_iso_date(as_of_date))
    lowest = sorted(report["inventory_summary"], key=lambda r: r["stock"])[:5]
    return json.dumps({
        "cash_balance": round(report["cash_balance"], 2),
        "inventory_value": round(report["inventory_value"], 2),
        "total_assets": round(report["total_assets"], 2),
        "top_selling_products": report["top_selling_products"],
        "lowest_stock_items": [{"item": r["item_name"], "stock": int(r["stock"])} for r in lowest],
    }, default=float)


# ---------------------------------------------------------------------------
# 4. AGENTS
# ---------------------------------------------------------------------------

# Set up your agents and create an orchestration agent
def build_agent_team() -> ToolCallingAgent:
    """Create the five agents and return the orchestrator (which manages the workers)."""
    api_key = os.getenv("UDACITY_OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("UDACITY_OPENAI_API_KEY is missing - add it to your .env file.")
    try:
        model = OpenAIServerModel(model_id=MODEL_ID, api_base=API_BASE, api_key=api_key)
    except ImportError:
        # openai extra not installed -> fall back to LiteLLM (pip install "smolagents[litellm]")
        from smolagents import LiteLLMModel
        model = LiteLLMModel(model_id=f"openai/{MODEL_ID}", api_base=API_BASE, api_key=api_key)

    inventory_agent = ToolCallingAgent(
        tools=[check_item_availability, get_inventory_overview, restock_low_inventory],
        model=model, name="inventory_agent", max_steps=8,
        description=("Checks catalogue match, stock levels and supplier lead times for requested items, "
                     "and places proactive restock orders. Give it the item lines, request date and deadline."),
        instructions=("You are the inventory specialist. Use check_item_availability once per requested item. "
                      "Use restock_low_inventory only when asked to restock. Reply with a short factual summary "
                      "per item (available / needs restock / cannot supply and why). Never mention costs."),
    )
    quoting_agent = ToolCallingAgent(
        tools=[lookup_quote_history, calculate_quote],
        model=model, name="quoting_agent", max_steps=8,
        description=("Produces an itemised quote with bulk discount for order lines. Give it the lines "
                     "(description + quantity), request date and delivery deadline."),
        instructions=("You are the quoting specialist. Call lookup_quote_history with 1-3 keywords from the "
                      "request for context, then call calculate_quote ONCE with the exact lines. Report the quote "
                      "exactly as returned (never change a price) and explain the discount tier. Never mention "
                      "cost or margin."),
    )
    sales_agent = ToolCallingAgent(
        tools=[check_cash_position, process_order],
        model=model, name="sales_agent", max_steps=8,
        description=("Finalises customer orders and records the transactions. Give it the same lines, request "
                     "date and delivery deadline that were quoted."),
        instructions=("You finalise sales. Call check_cash_position, then call process_order ONCE with the exact "
                      "lines. Report status, fulfilled lines, declined lines with reasons, total and delivery date "
                      "exactly as returned. Never mention cash balances."),
    )
    business_advisor = ToolCallingAgent(
        tools=[get_financial_report, get_inventory_overview],
        model=model, name="business_advisor", max_steps=6,
        description="Analyses financial results and recommends operational improvements.",
        instructions=("You are a business advisor for a paper company. Read the report, then give 3-5 concrete, "
                      "numbers-backed recommendations on pricing, restocking and product range."),
    )

    orchestrator = ToolCallingAgent(
        tools=[], model=model, name="orchestrator", max_steps=14,
        managed_agents=[inventory_agent, quoting_agent, sales_agent],
        instructions=(
            "You are the customer-facing orchestrator for Beaver's Choice Paper Company.\n"
            "For each request:\n"
            "1. Extract the items as lines of {description, quantity} and the delivery deadline (YYYY-MM-DD). "
            "Convert reams to sheets (1 ream = 500 sheets). Boxes/packets/rolls with no stated pack size count as 1 unit each. "
            "Use the request date given in the message.\n"
            "2. Ask inventory_agent to check availability of the lines.\n"
            "3. Ask quoting_agent for a quote for the same lines.\n"
            "4. Ask sales_agent to finalise the order with the same lines.\n"
            "5. Ask inventory_agent to restock low inventory for the request date.\n"
            "6. Write the final customer reply: greeting, itemised fulfilled lines with quantities and prices, "
            "the bulk discount and why it applies, order total, expected delivery date, and for every item we "
            "could not supply a clear, polite reason and (if sensible) an alternative.\n"
            "Rules: base every number on tool output, never invent prices. Never reveal costs, margins, cash "
            "balances, internal errors or personal data. If nothing can be supplied, say so and explain why."
        ),
    )
    orchestrator.business_advisor = business_advisor   # run separately after all requests
    return orchestrator


def handle_customer_request(orchestrator: ToolCallingAgent, request_text: str) -> str:
    """Run one customer request through the team; never leak internal errors to the customer."""
    try:
        return str(orchestrator.run(request_text, reset=True))
    except Exception as error:                                # noqa: BLE001
        print(f"[internal] agent run failed: {error}")
        return ("We're sorry - we couldn't complete your request right now. "
                "Please resend it and our team will follow up promptly.")


# ---------------------------------------------------------------------------
# 5. EVALUATION
# ---------------------------------------------------------------------------

def run_test_scenarios():
    print("Initializing Database...")
    init_database(db_engine)
    try:
        quote_requests_sample = pd.read_csv("quote_requests_sample.csv")
        quote_requests_sample["request_date"] = pd.to_datetime(
            quote_requests_sample["request_date"], format="%m/%d/%y", errors="coerce"
        )
        quote_requests_sample.dropna(subset=["request_date"], inplace=True)
        quote_requests_sample = quote_requests_sample.sort_values("request_date")
    except Exception as e:
        print(f"FATAL: Error loading test data: {e}")
        return

    # Get initial state
    initial_date = quote_requests_sample["request_date"].min().strftime("%Y-%m-%d")
    report = generate_financial_report(initial_date)
    current_cash = report["cash_balance"]
    current_inventory = report["inventory_value"]

    orchestrator = build_agent_team()

    results = []
    for idx, row in quote_requests_sample.iterrows():
        request_date = row["request_date"].strftime("%Y-%m-%d")

        print(f"\n=== Request {idx+1} ===")
        print(f"Context: {row['job']} organizing {row['event']}")
        print(f"Request Date: {request_date}")
        print(f"Cash Balance: ${current_cash:.2f}")
        print(f"Inventory Value: ${current_inventory:.2f}")

        # Process request
        request_with_date = f"{row['request']} (Date of request: {request_date})"

        orders_before = len(ORDER_LOG)
        response = handle_customer_request(orchestrator, request_with_date)
        new_orders = ORDER_LOG[orders_before:]
        order_status = new_orders[-1]["status"] if new_orders else "no_order_recorded"
        order_total = new_orders[-1]["order_total"] if new_orders else 0.0

        # Update state
        report = generate_financial_report(request_date)
        current_cash = report["cash_balance"]
        current_inventory = report["inventory_value"]

        print(f"Response: {response}")
        print(f"Order status: {order_status}")
        print(f"Updated Cash: ${current_cash:.2f}")
        print(f"Updated Inventory: ${current_inventory:.2f}")

        results.append(
            {
                "request_id": idx + 1,
                "request_date": request_date,
                "cash_balance": current_cash,
                "inventory_value": current_inventory,
                "order_status": order_status,
                "order_total": order_total,
                "response": response,
            }
        )

        time.sleep(1)

    # Final report
    final_date = quote_requests_sample["request_date"].max().strftime("%Y-%m-%d")
    final_report = generate_financial_report(final_date)
    print("\n===== FINAL FINANCIAL REPORT =====")
    print(f"Final Cash: ${final_report['cash_balance']:.2f}")
    print(f"Final Inventory: ${final_report['inventory_value']:.2f}")

    # Business advisor reviews the whole run (stand-out feature)
    try:
        advice = orchestrator.business_advisor.run(
            f"Review the company's position as of {final_date} and recommend improvements.")
        print("\n===== BUSINESS ADVISOR =====")
        print(advice)
    except Exception as e:                                    # noqa: BLE001
        print(f"[internal] advisor failed: {e}")

    # Save results
    pd.DataFrame(results).to_csv("test_results.csv", index=False)
    return results


if __name__ == "__main__":
    results = run_test_scenarios()
