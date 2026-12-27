-- SQLite. Each query starts with "-- name:" so 02_run_sql.py can save its result.
-- Sales figures use Completed orders only.

-- name: kpi_summary
SELECT COUNT(*) AS completed_orders,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(net_sales), 2) AS net_sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(net_sales), 2) AS margin_pct,
       ROUND(AVG(net_sales), 2) AS avg_order_value
FROM orders
WHERE order_status = 'Completed';

-- name: monthly_trend
WITH m AS (
    SELECT year_month,
           SUM(net_sales) AS sales,
           SUM(profit) AS profit,
           SUM(discount_amount) / SUM(gross_sales) AS discount_rate
    FROM orders
    WHERE order_status = 'Completed'
    GROUP BY year_month
)
SELECT year_month,
       ROUND(sales, 2) AS sales,
       ROUND(profit, 2) AS profit,
       ROUND(100 * discount_rate, 2) AS discount_pct,
       ROUND(sales - LAG(sales) OVER (ORDER BY year_month), 2) AS mom_change,
       ROUND(100.0 * (sales / LAG(sales) OVER (ORDER BY year_month) - 1), 2) AS mom_pct
FROM m
ORDER BY year_month;

-- name: biggest_monthly_drops
WITH m AS (
    SELECT year_month, SUM(net_sales) AS sales
    FROM orders WHERE order_status = 'Completed'
    GROUP BY year_month
), d AS (
    SELECT year_month, sales,
           LAG(sales) OVER (ORDER BY year_month) AS previous_sales
    FROM m
)
SELECT year_month,
       ROUND(previous_sales, 2) AS previous_sales,
       ROUND(sales, 2) AS sales,
       ROUND(sales - previous_sales, 2) AS change_amount,
       ROUND(100.0 * (sales / previous_sales - 1), 2) AS change_pct
FROM d
WHERE sales < previous_sales
ORDER BY change_amount
LIMIT 10;

-- name: discount_impact
WITH x AS (
    SELECT CASE
             WHEN i.discount_percentage = 0    THEN '0: none'
             WHEN i.discount_percentage <= 0.1 THEN '1: 0-10%'
             WHEN i.discount_percentage <= 0.2 THEN '2: 10-20%'
             WHEN i.discount_percentage <= 0.3 THEN '3: 20-30%'
             WHEN i.discount_percentage <= 0.4 THEN '4: 30-40%'
             WHEN i.discount_percentage <= 0.5 THEN '5: 40-50%'
             ELSE '6: 50%+'
           END AS discount_band,
           i.net_sales, i.profit
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.order_status = 'Completed'
)
SELECT discount_band,
       COUNT(*) AS line_items,
       ROUND(SUM(net_sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(net_sales), 2) AS margin_pct,
       ROUND(100.0 * AVG(profit < 0), 2) AS loss_making_pct
FROM x
GROUP BY discount_band
ORDER BY discount_band;

-- name: category_performance
SELECT p.product_category,
       ROUND(SUM(i.net_sales), 2) AS sales,
       ROUND(SUM(i.profit), 2) AS profit,
       ROUND(100.0 * SUM(i.profit) / SUM(i.net_sales), 2) AS margin_pct,
       ROUND(100 * AVG(i.discount_percentage), 2) AS avg_discount_pct
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_category
ORDER BY profit DESC;

-- name: return_reasons
SELECT return_reason,
       COUNT(*) AS returns,
       ROUND(SUM(net_sales), 2) AS sales_returned
FROM orders
WHERE order_status = 'Returned'
GROUP BY return_reason
ORDER BY returns DESC;

-- name: churn_features
-- Behaviour up to 2025-06-30; churned = no completed order in the next 6 months.
WITH history AS (
    SELECT customer_id,
           COUNT(*) AS orders,
           SUM(order_status = 'Completed') AS completed_orders,
           CAST(julianday('2025-06-30') - julianday(MAX(
               CASE WHEN order_status = 'Completed' THEN order_date END)) AS INT) AS recency_days,
           SUM(CASE WHEN order_status = 'Completed' THEN net_sales ELSE 0 END) AS spend,
           SUM(discount_amount) / SUM(gross_sales) AS discount_rate,
           AVG(customer_rating) AS avg_rating,
           AVG(order_status = 'Returned') AS return_rate,
           AVG(order_status = 'Cancelled') AS cancel_rate,
           AVG(delivery_status = 'Delayed') AS delay_rate
    FROM orders
    WHERE order_date <= '2025-06-30'
    GROUP BY customer_id
    HAVING SUM(order_status = 'Completed') > 0
), future AS (
    SELECT DISTINCT customer_id
    FROM orders
    WHERE order_date > '2025-06-30' AND order_status = 'Completed'
)
SELECT h.*, c.customer_segment, c.customer_country,
       CASE WHEN f.customer_id IS NULL THEN 1 ELSE 0 END AS churned
FROM history h
JOIN customers c ON c.customer_id = h.customer_id
LEFT JOIN future f ON f.customer_id = h.customer_id;
