# Power BI Build Guide

This project includes a browser dashboard for GitHub Pages, but the dataset is also structured for a Power BI version.

## Data Model

Import `data/processed/sales_transactions_clean.csv` into Power BI as a single fact table named `Sales`.

Recommended date table:

```DAX
Calendar =
ADDCOLUMNS (
    CALENDAR ( MIN ( Sales[order_date] ), MAX ( Sales[order_date] ) ),
    "Year", YEAR ( [Date] ),
    "Month", FORMAT ( [Date], "YYYY-MM" ),
    "Quarter", "Q" & FORMAT ( [Date], "Q" )
)
```

Create a relationship:

`Calendar[Date]` one-to-many `Sales[order_date]`

## Measures

```DAX
Revenue = SUM ( Sales[net_revenue] )

Profit = SUM ( Sales[profit] )

Orders = COUNTROWS ( Sales )

Completed Orders =
CALCULATE ( [Orders], Sales[returned_flag] = 0 )

Units Sold = SUM ( Sales[quantity] )

Unique Customers = DISTINCTCOUNT ( Sales[customer_id] )

Average Order Value =
DIVIDE ( [Revenue], [Completed Orders] )

Profit Margin % =
DIVIDE ( [Profit], [Revenue] )

Return Rate % =
DIVIDE ( SUM ( Sales[returned_flag] ), [Orders] )

Revenue Previous Month =
CALCULATE ( [Revenue], DATEADD ( Calendar[Date], -1, MONTH ) )

Revenue Growth % =
DIVIDE ( [Revenue] - [Revenue Previous Month], [Revenue Previous Month] )
```

## Suggested Report Pages

1. Executive Overview: KPI cards, monthly revenue/profit trend, category revenue mix, region ranking.
2. Product Performance: product table, margin heatmap, return rate by category, discount impact.
3. Customer and Channel Analysis: segment contribution, channel margin, revenue per customer.
4. Drill Through: product-level detail with order status, city, payment method, and customer segment.

## Dashboard Interactions

Use slicers for year, region, channel, category, and customer segment. Enable drill-through from product and category visuals into the detail page.
