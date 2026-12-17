# Step 1: Problem and plan

> Written **before** any code. This is the brief I would hand to a manager to agree on what we are
> solving, how we will know it worked, and in what order the work will happen.

## 1. Business question

*BuildMart Supply* is the same **fictional** building-materials distributor as in
[Customer 360](https://github.com/newneww/customer-360-data-pipeline). That project gave every real
customer **one customer ID** across the ERP, the POS and LINE OA. Now the company can finally look
at what each customer buys, but it still treats every customer the same: the same LINE broadcast,
the same visit frequency from the sales team, the same promotion.

**The question:** *Which groups of customers do we have, how is each group behaving, and what
should we do next for each one?*

## 2. Who needs the answer, and what it changes

| Team | Today | With this project |
|---|---|---|
| CRM / marketing | One broadcast to everyone | A segment per customer, each with its own message and offer |
| Sales | Visits whoever calls most | A ranked list: who to protect, who to grow, who to win back |
| Category management | Sees product sales, not baskets | Which products are bought together, and which customers are missing an obvious one |
| Management | Knows revenue, not the health of the customer base | How many new customers stay, and where revenue is concentrated |

## 3. What the project delivers

1. A **customer feature table**: one row per customer with recency, frequency, monetary value,
   categories bought, channels and tenure.
2. **Segments**: every customer in exactly one named segment, each with a recommended action.
3. A **cohort retention table**: of the customers who first bought in a given month, how many still
   buy 1, 3, 6 and 12 months later.
4. **Cross-sell rules** and a **next-best-product list** per customer.
5. A **dashboard** (Power BI) and a one-page **insight memo** with three sized recommendations.

## 4. How we will know it worked (success metrics)

This is an analysis, not a matching problem, so "accuracy" means something different for each part:

| Part | Metric | Target | Why |
|---|---|---|---|
| Segments | Every segment is big enough to act on | each ≥ 3% of customers | A segment of 20 people does not justify its own campaign |
| Segments | Every segment has a different recommended action | 100% | Two segments with the same action should be one segment |
| Segments | Stable over time | ≥ 80% of customers keep their segment when re-run one month earlier | Segments that reshuffle every month cannot be managed |
| Clustering | K-Means compared with rule-based RFM | silhouette score **and** a business reading of each cluster | A higher score that nobody can explain does not win |
| Cross-sell | Rules found on older data predict later purchases | hit rate @3 beats the "best sellers" baseline on a hold-out period | Proves the rules are better than the obvious guess |
| Memo | Every recommendation is sized | 3 recommendations, each with a THB estimate | Management decides on money, not on charts |
| Reproducibility | One command, same result every run, checked in CI | yes | Same standard as Customer 360 |

## 5. Scope and assumptions

**In scope:** transactions from all three systems; RFM; K-Means; cohort retention; market basket
analysis; dashboard; memo.

**Out of scope:** predicting who will stop buying (that is the next project, churn prediction),
measuring whether a campaign worked (the project after), prices and margins by supplier.

**Assumptions**
- Transactions are recorded against **source IDs** (ERP code, POS member ID, LINE user ID) and joined
  to customers through Customer 360's lookup table. We use that table as it is, mistakes included,
  because that is what a real team would have. Step 3 checks how much its errors change the answers.
- The data is synthetic. The generator plants some behaviour on purpose (for example, tiles bought
  with tile adhesive). Step 2 lists every planted pattern, and later steps check that the analysis
  **finds** them: a way to test the method, not to show off the data.

## 6. Risks

| Risk | Impact | How the plan handles it |
|---|---|---|
| Segments nobody acts on | Wasted analysis | Each segment must come with an action, agreed in the memo |
| Seasonality read as behaviour (rainy season dip) | Customers wrongly called "at risk" | Compare with the same month last year; recency thresholds per customer type |
| Customer 360 matching errors (one customer split in two) | Under-counted frequency, wrong segment | Step 3 measures how many customers change segment when the true IDs are used |
| Data leakage in the cross-sell test | Over-optimistic hit rate | Rules learned only on months before the hold-out period |
| Over-fitting to planted patterns | Method only works here | Patterns listed openly in Step 2; results explained in business terms |

## 7. The plan

Each step ends with a short write-up in `docs/` with the same headings as Customer 360: business
question, plan, what I did, findings, decisions, next step.

| # | Step | Deliverable |
|---|---|---|
| 1 | Problem and plan | this page |
| 2 | Data design | transaction generator; list of planted patterns |
| 3 | Data model and exploration | star schema (customers, products, orders, order lines); revenue, seasonality, concentration; effect of Customer 360 errors |
| 4 | RFM segmentation | scores, named segments, action per segment, stability check |
| 5 | K-Means clustering | scaling, choosing k, silhouette, comparison with RFM |
| 6 | Cohort retention | retention table and curve by customer type and channel |
| 7 | Market basket and next best product | support, confidence, lift; hold-out test against the best-seller baseline |
| 8 | Results | dashboard, insight memo, one-command pipeline, CI |
| 9 | BigQuery | tables and views for the dashboard |
