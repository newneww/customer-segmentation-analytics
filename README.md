# Customer Segmentation & CRM Analytics

**Same customers, different needs.** Customer 360 gave every customer of a building-materials
distributor one ID. This project looks at what those customers buy, splits them into groups the
CRM and sales teams can act on, measures how many new customers stay, and finds which products
customers are missing.

> Status: **Step 2 of 9 done** (problem and plan, data design). Built one step at a time; each step is written
> up before and after the work.

Part of a series on one fictional company, *BuildMart Supply*:

1. [Customer 360 Data Pipeline](https://github.com/newneww/customer-360-data-pipeline): one customer ID across ERP, POS and LINE OA
2. **Customer Segmentation & CRM Analytics** (this repo): who the customers are and what to do for each group
3. Churn prediction: who is about to stop buying (planned)
4. Campaign impact: did the win-back campaign work, and was it worth it (planned)

## How to read this repo

| If you have… | Read |
|---|---|
| 2 minutes | This page |
| 10 minutes | [Problem and plan](docs/00_problem_and_plan.md): the business case, success metrics, risks and plan |
| 10 more | [Data design](docs/01_data_design.md): the sales data and the patterns planted in it |
| Want to run it yourself (Thai) | [วิธีรันเองทีละ step](docs/how_to_run_th.md) |

## How success is measured

| Part | Target |
|---|---|
| Segments | each ≥ 3% of customers, each with its own action, ≥ 80% stable month to month |
| Clustering | K-Means compared with RFM by silhouette score **and** business reading |
| Cross-sell | beats the "best sellers" baseline (hit rate @3) on a hold-out period |
| Memo | 3 recommendations, each sized in THB |

Why these targets: [Problem and plan, section 4](docs/00_problem_and_plan.md#4-how-we-will-know-it-worked-success-metrics).

## Plan and progress

| # | Step | Status |
|---|---|---|
| 1 | [Problem and plan](docs/00_problem_and_plan.md) | ✅ done |
| 2 | [Data design](docs/01_data_design.md): transaction generator and planted patterns | ✅ done |
| 3 | Data model and exploration | next |
| 4 | RFM segmentation | |
| 5 | K-Means clustering vs. RFM | |
| 6 | Cohort retention | |
| 7 | Market basket and next best product | |
| 8 | Results: dashboard, insight memo, one command, CI | |
| 9 | BigQuery | |

## The data

All data is **synthetic** and the company is **fictional**; no real person's data is used.

| File | Rows | What |
|---|---|---|
| `data/raw/orders.csv` | 48,940 | orders Jan 2024 – Jun 2026, recorded against ERP / POS / LINE source IDs |
| `data/raw/order_lines.csv` | 175,912 | products in each order |
| `data/raw/products.csv` | 60 | SKUs in 10 categories, price and cost |
| `data/raw/erp_invoices.csv` | 24,248 | credit invoices: due and paid dates |
| `data/customer360/customer_xref.csv` | 5,233 | source ID → customer ID, from Customer 360 |

Rebuild with `python data/generate.py` (same files every run).

## Run it

Open in the browser with **Code → Codespaces → Create codespace on main** (Python 3.12 and the
requirements install themselves), or locally:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Stack

Python (pandas, NumPy, scikit-learn, matplotlib) · pytest · Jupyter · SQL · Power BI · Google BigQuery
