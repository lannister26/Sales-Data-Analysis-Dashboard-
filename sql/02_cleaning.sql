-- Load raw CSV first:
-- \copy sales_transactions_raw FROM 'data/raw/sales_transactions_raw.csv' WITH CSV HEADER

INSERT INTO sales_transactions_clean (
    order_id,
    order_date,
    year,
    month,
    quarter,
    customer_id,
    customer_segment,
    region,
    city,
    channel,
    product_name,
    category,
    quantity,
    unit_price,
    unit_cost,
    discount_pct,
    shipping_cost,
    payment_method,
    order_status,
    gross_revenue,
    net_revenue,
    profit,
    returned_flag
)
WITH deduped AS (
    SELECT *
    FROM (
        SELECT
            raw.*,
            ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date DESC) AS row_num
        FROM sales_transactions_raw raw
    ) ranked
    WHERE row_num = 1
),
standardized AS (
    SELECT
        order_id,
        order_date,
        EXTRACT(YEAR FROM order_date)::INTEGER AS year,
        TO_CHAR(order_date, 'YYYY-MM') AS month,
        CONCAT(EXTRACT(YEAR FROM order_date)::INTEGER, '-Q', EXTRACT(QUARTER FROM order_date)::INTEGER) AS quarter,
        customer_id,
        INITCAP(customer_segment) AS customer_segment,
        INITCAP(region) AS region,
        INITCAP(city) AS city,
        channel,
        product_name,
        category,
        quantity,
        unit_price,
        unit_cost,
        COALESCE(discount_pct, 0) AS discount_pct,
        shipping_cost,
        payment_method,
        order_status,
        ROUND(quantity * unit_price, 2) AS gross_revenue,
        CASE
            WHEN order_status = 'Returned' THEN 0
            ELSE ROUND(quantity * unit_price * (1 - COALESCE(discount_pct, 0)), 2)
        END AS net_revenue,
        CASE
            WHEN order_status = 'Returned' THEN ROUND(-shipping_cost, 2)
            ELSE ROUND((quantity * unit_price * (1 - COALESCE(discount_pct, 0))) - (quantity * unit_cost) - shipping_cost, 2)
        END AS profit,
        CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END AS returned_flag
    FROM deduped
)
SELECT *
FROM standardized
WHERE order_id IS NOT NULL
  AND order_date IS NOT NULL
  AND quantity > 0
  AND unit_price >= 0
  AND unit_cost >= 0
  AND discount_pct BETWEEN 0 AND 1;
