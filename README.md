# Sales Data Analysis Dashboard

![Project Type](https://img.shields.io/badge/Project-Business%20Intelligence-2563eb)
![Tools](https://img.shields.io/badge/Tools-SQL%20%7C%20Excel%20%7C%20Power%20BI%20%7C%20JavaScript-0f9f6e)
![Status](https://img.shields.io/badge/Status-Portfolio%20Ready-e36a2c)

An end-to-end business intelligence project that analyzes multi-year sales performance across products, regions, channels, and customer segments. It is built to be portfolio-ready: reproducible data pipeline, SQL analysis, Power BI-ready measures, and an interactive browser dashboard.

## Live Dashboard

After GitHub Pages is enabled for this repository, open:

**Dashboard:** `https://lannister26.github.io/Sales-Data-Analysis-Dashboard-/dashboard/`

You can also open `dashboard/index.html` locally. The dashboard works without installing packages because the processed dataset is exported into `dashboard/data.js`.

## Executive Snapshot

| Metric | Value |
| --- | ---: |
| Revenue | $8.21M |
| Profit | $3.35M |
| Orders | 12,636 |
| Units Sold | 34,776 |
| Customers | 1,350 |
| Profit Margin | 40.9% |
| Return Rate | 4.7% |

## Business Objective

Sales leaders need to know which products and channels are growing revenue, which areas are protecting margin, and where returns or discounts are reducing profit. This project answers those questions through KPI tracking, trend analysis, product drill-downs, and actionable recommendations.

## What This Project Demonstrates

- Data cleaning and transformation using SQL-style logic
- Revenue, profit, AOV, return-rate, and margin KPI design
- Product, region, channel, and customer segment analysis
- Interactive dashboard design with filters and drill-down tables
- Power BI-ready data model and DAX measures
- Clear business storytelling for decision-making

## Project Structure

```text
Sales-Data-Analysis-Dashboard/
  dashboard/                 Interactive browser dashboard
  data/
    raw/                     Raw generated transaction data
    processed/               Clean CSV and summary JSON
  docs/                      Project explanation and Power BI guide
  scripts/                   Reproducible data generation pipeline
  sql/                       Schema, cleaning, and analysis SQL
```

## Dataset

The dataset contains realistic synthetic sales transactions for 2023-2025:

- 12,648 raw rows
- 12,636 cleaned rows after deduplication
- 16 products across 6 categories
- 4 sales regions and 4 channels
- Consumer, Small Business, and Enterprise segments
- Intentional raw data issues: duplicates, missing discounts, inconsistent casing

## Dashboard Features

- KPI cards for revenue, profit, orders, AOV, margin, units, and return rate
- Filters for year, region, channel, category, and customer segment
- Monthly revenue trend chart
- Category revenue mix chart
- Region, channel, and segment ranking visuals
- Product-level drill-down table
- Dynamic action insights based on selected filters

## Dashboard Preview

The browser dashboard includes:

1. Executive KPI overview
2. Monthly revenue trend
3. Category revenue mix
4. Region and channel rankings
5. Product drill-down table
6. Filter-responsive business insights

## SQL Analysis

The SQL folder includes:

- `01_schema.sql`: raw and cleaned table definitions
- `02_cleaning.sql`: deduplication, standardization, missing-value handling, revenue/profit recalculation
- `03_business_analysis.sql`: executive KPIs, monthly trends, product performance, region/channel analysis, and customer profitability

## Power BI Version

See `docs/power_bi_build_guide.md` for:

- Recommended data model
- Calendar table
- DAX measures
- Report page layout
- Drill-through suggestions

## Key Business Insights

- Online sales are the largest revenue contributor, but return rate and discounting should be watched closely.
- Technology and Electronics products generate premium revenue and should be prioritized for availability planning.
- Apparel has higher return risk, suggesting a need for product-page clarity, quality checks, and size-fit improvements.
- Enterprise customers create larger baskets, making them strong candidates for retention campaigns.
- Q4 sales lift is meaningful, but profit margin should be tracked during promotional periods.

## How To Reproduce

Run the generator from the project root:

```powershell
python scripts\generate_sales_data.py
```

If Python is not on PATH, use any Python 3.10+ interpreter. The script recreates the raw CSV, clean CSV, summary JSON, and dashboard data file.

## Portfolio Summary

This project simulates the type of analytics work expected in business analyst, data analyst, BI developer, and junior data engineering roles: cleaning messy transaction data, building reliable metrics, designing dashboards for decision-makers, and explaining insights in business language.

## Resume Bullet Version

Built an end-to-end Sales Data Analysis Dashboard using SQL, Excel-style cleaning logic, Power BI-ready measures, and an interactive web dashboard to analyze $8.21M in sales across products, regions, channels, and customer segments, delivering actionable insights on revenue growth, product performance, margins, and return risk.
