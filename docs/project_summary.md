# Project Summary

## Business Problem

The sales leadership team needs a single view of revenue, margin, product performance, customer behavior, and return risk across regions and sales channels. The goal is to identify where growth is coming from, where profit is leaking, and which business actions should be prioritized.

## Dataset

The project uses a reproducible synthetic sales dataset with realistic business structure:

- 12,648 raw transaction rows
- 12,636 cleaned transaction rows after deduplication
- 3 years of sales history: 2023 to 2025
- Regions: North, South, West, Central
- Channels: Online, Retail, Partner, Inside Sales
- Categories: Technology, Electronics, Furniture, Apparel, Home, Outdoor
- Customer segments: Consumer, Small Business, Enterprise

The raw data intentionally includes a small number of missing discounts, duplicate orders, and inconsistent city casing so the cleaning process is visible and explainable.

## Analysis Workflow

1. Generated a realistic raw transaction dataset.
2. Cleaned duplicate orders, standardized casing, imputed missing discount values, and recalculated revenue/profit.
3. Built SQL scripts for schema creation, cleaning logic, and business analysis.
4. Created a dashboard-ready dataset for a browser-based interactive dashboard.
5. Documented the Power BI model and DAX measures for a native Power BI implementation.

## Key Insights

- Online sales produce the highest revenue volume, but return rate and discounting need to be monitored before increasing spend.
- Technology and Electronics drive premium revenue and are important categories for inventory planning.
- Apparel has elevated return risk, making it a candidate for product-page improvements and quality review.
- Enterprise customers have larger basket sizes and are strong candidates for retention and account-based campaigns.
- Q4 creates a revenue lift, but margin should be tracked closely because discount depth can reduce profit quality.

## Recruiter Talking Points

- Demonstrates end-to-end analytics ownership: data generation, SQL cleaning, KPI design, dashboarding, and business storytelling.
- Shows knowledge of revenue, margin, return rate, AOV, segmentation, and drill-down analysis.
- Uses reproducible scripts and clear documentation, making the project easy to audit on GitHub.
- Includes a browser dashboard for portfolio viewing and a Power BI guide for business intelligence relevance.
