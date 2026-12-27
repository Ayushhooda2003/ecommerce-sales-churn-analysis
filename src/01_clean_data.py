"""Clean the raw CSVs with pandas and load them into SQLite."""
import sqlite3
import pandas as pd
from config import DATA, DB, TABLES

orders = pd.read_csv(DATA / "ecommerce_sales_customer_analytics_150k.csv",
                     parse_dates=["order_date"])
items = pd.read_csv(DATA / "order_items.csv")
customers = pd.read_csv(DATA / "customer_master.csv")
products = pd.read_csv(DATA / "product_catalog.csv")

raw_rows = len(orders)
orders = orders.drop_duplicates(subset="order_id")
for df in (orders, items, customers, products):
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        df[col] = df[col].str.strip()

# Missing values here are meaningful, so label them instead of dropping rows.
orders["return_status"] = orders["return_status"].fillna("Not Returned")
orders["return_reason"] = orders["return_reason"].fillna("Not Applicable")
orders["campaign_name"] = orders["campaign_name"].fillna("No Campaign")
orders["coupon_code"] = orders["coupon_code"].fillna("No Coupon")
# Ratings and delivery days stay empty for cancelled orders (no fake values).

orders["discount_pct"] = (orders["discount_amount"]
                          / orders["gross_sales"].where(orders["gross_sales"] > 0))
orders["year_month"] = orders["order_date"].dt.strftime("%Y-%m")
orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d")

# Data quality check: do line items add up to the order total?
item_net = items.groupby("order_id")["net_sales"].sum()
mismatch = (orders.set_index("order_id")["net_sales"] - item_net).abs() > 0.1
quality = pd.DataFrame({
    "check": ["raw order rows", "clean order rows", "line item rows",
              "% orders where items do not match order total"],
    "value": [raw_rows, len(orders), len(items), round(mismatch.mean() * 100, 2)],
})
quality.to_csv(TABLES / "data_quality.csv", index=False)
print(quality.to_string(index=False))

with sqlite3.connect(DB) as con:
    for name, df in {"orders": orders, "order_items": items,
                     "customers": customers, "products": products}.items():
        df.to_sql(name, con, if_exists="replace", index=False)
    con.execute("CREATE INDEX IF NOT EXISTS ix_cust ON orders(customer_id, order_date)")
    con.execute("CREATE INDEX IF NOT EXISTS ix_item ON order_items(order_id)")
print("Saved", DB)
