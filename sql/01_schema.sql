-- Sales Data Analysis Dashboard
-- Database target: PostgreSQL 14+

DROP TABLE IF EXISTS sales_transactions_raw;
DROP TABLE IF EXISTS sales_transactions_clean;

CREATE TABLE sales_transactions_raw (
    order_id TEXT,
    order_date DATE,
    customer_id TEXT,
    customer_segment TEXT,
    region TEXT,
    city TEXT,
    channel TEXT,
    product_name TEXT,
    category TEXT,
    quantity INTEGER,
    unit_price NUMERIC(12, 2),
    unit_cost NUMERIC(12, 2),
    discount_pct NUMERIC(5, 2),
    shipping_cost NUMERIC(12, 2),
    payment_method TEXT,
    order_status TEXT,
    gross_revenue NUMERIC(12, 2),
    net_revenue NUMERIC(12, 2),
    profit NUMERIC(12, 2)
);

CREATE TABLE sales_transactions_clean (
    order_id TEXT PRIMARY KEY,
    order_date DATE NOT NULL,
    year INTEGER NOT NULL,
    month TEXT NOT NULL,
    quarter TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    region TEXT NOT NULL,
    city TEXT NOT NULL,
    channel TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
    unit_cost NUMERIC(12, 2) NOT NULL CHECK (unit_cost >= 0),
    discount_pct NUMERIC(5, 2) NOT NULL CHECK (discount_pct BETWEEN 0 AND 1),
    shipping_cost NUMERIC(12, 2) NOT NULL CHECK (shipping_cost >= 0),
    payment_method TEXT NOT NULL,
    order_status TEXT NOT NULL,
    gross_revenue NUMERIC(12, 2) NOT NULL,
    net_revenue NUMERIC(12, 2) NOT NULL,
    profit NUMERIC(12, 2) NOT NULL,
    returned_flag INTEGER NOT NULL CHECK (returned_flag IN (0, 1))
);

CREATE INDEX idx_sales_clean_date ON sales_transactions_clean (order_date);
CREATE INDEX idx_sales_clean_region ON sales_transactions_clean (region);
CREATE INDEX idx_sales_clean_category ON sales_transactions_clean (category);
CREATE INDEX idx_sales_clean_channel ON sales_transactions_clean (channel);
