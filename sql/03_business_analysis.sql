-- Executive KPI snapshot
SELECT
    ROUND(SUM(net_revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS profit_margin_pct,
    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS unique_customers,
    ROUND(SUM(net_revenue) / NULLIF(COUNT(*) FILTER (WHERE returned_flag = 0), 0), 2) AS average_order_value,
    ROUND(AVG(returned_flag) * 100, 2) AS return_rate_pct
FROM sales_transactions_clean;

-- Monthly revenue, profit, and growth
WITH monthly AS (
    SELECT
        month,
        SUM(net_revenue) AS revenue,
        SUM(profit) AS profit,
        COUNT(*) AS orders
    FROM sales_transactions_clean
    GROUP BY month
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,
    orders,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 2) AS revenue_growth_pct
FROM monthly
ORDER BY month;

-- Product performance and operational risk
SELECT
    product_name,
    category,
    ROUND(SUM(net_revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS margin_pct,
    COUNT(*) AS orders,
    SUM(quantity) AS units_sold,
    ROUND(AVG(returned_flag) * 100, 2) AS return_rate_pct
FROM sales_transactions_clean
GROUP BY product_name, category
ORDER BY revenue DESC;

-- Region and channel comparison for go-to-market decisions
SELECT
    region,
    channel,
    ROUND(SUM(net_revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS margin_pct,
    COUNT(*) AS orders,
    ROUND(AVG(discount_pct) * 100, 2) AS average_discount_pct,
    ROUND(AVG(returned_flag) * 100, 2) AS return_rate_pct
FROM sales_transactions_clean
GROUP BY region, channel
ORDER BY revenue DESC;

-- Customer segment profitability
SELECT
    customer_segment,
    ROUND(SUM(net_revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(net_revenue), 0) * 100, 2) AS margin_pct,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(net_revenue) / NULLIF(COUNT(DISTINCT customer_id), 0), 2) AS revenue_per_customer
FROM sales_transactions_clean
GROUP BY customer_segment
ORDER BY revenue DESC;
