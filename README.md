# Retail AP/AR Cash Flow, Bank Reconciliation & Pricing Analytics

End-to-end analytics demo built with **synthetic/dummy retail data** to monitor accounts payable/receivable (AP/AR) aging, bank reconciliation accuracy, and landed-cost margin leakage.

> **Disclaimer:** All vendor names, customer names, invoices, bank statements, and tax examples in this repository are fictional demo data created for portfolio
presentation.
![Executive Dashboard](executive_dashboard.jpeg)
## Business Problem
Retail finance and tax/ops teams often lose time and margin due to:
- Manual tracking of installment due dates (*boletos*) and open AP/AR balances.
- Slow bank reconciliation across OFX, CSV, and Excel exports with date/amount variances.
- Hidden margin erosion when freight, discounts, and tax classifications (e.g., ST vs. normal rules) are not modeled together.

## Architecture & Workflow
1. **Data & Synthetic Generator (`src/generate_demo_data.py`)**: Creates mock `invoices_ap_ar`, `bank_statement`, and `items_pricing` datasets with realistic noise and unmatched records.
2. **ETL & Matching (`src/reconcile.py`)**: Standardizes dates/currencies, computes aging buckets, and matches bank transactions against invoices within a `±3-day` tolerance window.
3. **KPI Layer (`sql/kpis.sql`)**: Aggregates overdue exposure, reconciliation match rates, variance totals, and post-freight margins.
4. **Reporting (`dashboards/`)**: Executive views for 30-day cash projections, reconciliation exceptions, and item profitability.

## Key Metrics Tracked
- **AP/AR Aging Buckets:** Overdue, Due Today, 1–30d, 31–60d, 61–90d.
- **Reconciliation Audit:** `Matched`, `Amount Mismatch` (outside tolerance), and `Unmatched` counts/BRL totals.
- **Cash Projection:** 30-day expected inflows vs. outflows and top vendor/client concentration.
- **Landed Cost & Margin:** Gross margin before and after allocated freight and tax flags.

## Project Structure
```text
retail-cashflow-recon-analytics/
├── data/                  # Sample/generated CSV outputs (dummy data)
├── src/                   # Python generation & reconciliation scripts
├── sql/                   # Analytical queries & KPI definitions
├── dashboards/            # Power BI / Looker Studio screenshots & notes
└── README.md
