
# E-Commerce Sales & Customer Churn Analysis

SQL (SQLite) + Python (pandas, matplotlib, seaborn, scikit-learn) on a Kaggle
e-commerce dataset: 138,116 orders, 397,569 line items, 2021-2025.

## Dataset
This project uses the [E-Commerce dataset on Kaggle](https://www.kaggle.com/datasets/datascikhan/e-commerce-sales-and-customer-analytics?resource=download).
The raw CSV files are not included in this repository.

## Run it
1. Download the dataset and place these files in `data/`:
   - `ecommerce_sales_customer_analytics_150k.csv`
   - `order_items.csv`
   - `customer_master.csv`
   - `product_catalog.csv`
2. Install the requirements and run the analysis from the project folder:

```bash
pip install -r requirements.txt
python run_all.py
```

Results go to `outputs/tables` (CSV) and `outputs/charts` (PNG).

## Structure
- `src/01_clean_data.py`: cleaning, data quality check, load into SQLite
- `sql/analysis_queries.sql`: KPIs, monthly trend (LAG), drops, discounts,
  categories, returns, churn features (CTEs)
- `src/02_run_sql.py`: runs the queries
- `src/03_eda_charts.py`: seasonality and discount charts
- `src/04_churn_analysis.py`: churn comparison and logistic regression

## Findings (completed orders)
![Sales drop by month](02_sales_drop_by_month.png)
![Discount impact](03_discount_impact.png)

**Sales drop**
- The largest fall is every January: -47.5% on average from December (about 1.81M).
  The biggest single one was January 2022: -1.995M (-49.95%).
- February is the weakest month (average 1.64M), a further -17.9% from January.

**Discounts**
- Line-item margin falls from 52.5% (no discount) to 15.6% (40-50% off) and
  -7.3% (above 50% off), where 45% of lines lose money.
- November sales average 48% above October, but profit is about 6% lower.

**Churn**
- Definition: no completed order between 1 July and 31 December 2025.
  Features use only data up to 30 June 2025.
- 59.9% of 24,570 customers churned.
- None of the tested behaviours separates churned from retained customers
  (model ROC-AUC 0.50, the same as guessing). This dataset shows no churn driver.

## Recommendations
- Test a discount cap of 40%, with approval needed above it.
- Test smaller November-December discounts on part of the traffic.
- Plan January-February retention campaigns and measure them against a control group.
- Collect richer signals (visits, support tickets, email engagement) for churn.

## Limitations
- The data appears to be synthetic (inferred from its very regular patterns).
- About 8% of orders do not match the sum of their line items. Trends use the
  orders table; discount and category analysis use line items.
- `profit` equals net sales - product cost - shipping, so it still includes tax.
  Margins are overstated if tax is passed on to the government.
- - **Currency:** orders carry seven currency codes, but unit prices are identical
  across them, so amounts appear to share one base unit. No exchange rates are
  applied, and the unit is not confirmed. The January fall (33-53%), February low
  and lower margin at 40-50% discount hold within every code. The November profit
  fall does not hold for CAD or EUR.
- Discount results are associations, not proof of cause.
