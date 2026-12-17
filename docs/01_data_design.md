# Step 2: Data design

## Business question

What sales data do we have to work with, and how will we know whether the analysis finds what is
really in it?

## Plan

1. Use **synthetic** sales for the same fictional company and the same customers as
   [Customer 360](https://github.com/newneww/customer-360-data-pipeline), so the two projects tell
   one story.
2. Record every sale against a **source ID** (ERP code, POS member ID, LINE user ID), the way each
   system really stores it. To see a customer's history you must go through Customer 360's lookup
   table, mistakes included.
3. Give each customer type its own buying habit, add seasons, customers who stop buying, and late
   payers, so the data has the shape of a real distributor's.
4. **Plant** a small number of patterns on purpose and list them here. Later steps must find them
   without being told: that is how we test the method.
5. Keep an **answer key** of the planted behaviour per real customer, for checking only.
6. Fixed random seed: anyone who runs the script gets byte-identical files.

## What I did

[`data/generate.py`](../data/generate.py) reads Customer 360's files and writes 30 months of sales,
January 2024 to June 2026 (snapshot date 30 June 2026).

```bash
python data/generate.py
```

```
products            60
orders          48,940   (ERP 24,248, POS 19,868, LINE 4,824)
  walk-in, no customer ID  3,519
order lines    175,912
ERP invoices    24,248   (unpaid at 2026-06-30: 740)
revenue THB    1,244,912,149
real customers who bought   2,517 of 2,774 (938 stop buying before 2026-06-30)
```

Running it twice gives byte-identical files (checked with `md5sum` and `git diff`). It takes about
15 seconds.

### Inputs (from Customer 360)

Copied into [`data/customer360/`](../data/customer360/README.md), so this project runs on its own.

| File | What it is | Used for |
|---|---|---|
| `customers_true.csv` | The 3,000 real customers and their type | Generator only |
| `customer_truth.csv` | Source record → real customer | Generator; Step 3 to measure the effect of matching errors |
| `customer_xref.csv` | Source record → Customer 360's customer ID (its answer, mistakes included) | **The analysis** joins sales to customers through this |
| `pos_branches.csv` | POS member → home branch | Generator only |

### Outputs

| File | Rows | Grain | Purpose |
|---|---|---|---|
| `data/raw/products.csv` | 60 | one SKU | product master: category, unit, list price, unit cost |
| `data/raw/orders.csv` | 48,940 | one order | date, channel, **source ID**, branch (POS), payment method |
| `data/raw/order_lines.csv` | 175,912 | one product in an order | SKU, quantity, unit price, discount, net amount |
| `data/raw/erp_invoices.csv` | 24,248 | one credit invoice | due date (30 days) and paid date; blank = still unpaid |
| `data/truth/customer_behaviour.csv` | 2,774 | one real customer | planted behaviour. **Answer key: never an input to the analysis** |

All amounts are in THB, before VAT. `net_amount_thb = qty × unit_price_thb × (1 − discount_pct)`.

### Products: 60 SKUs in 10 categories

| Category | Examples | Margin | Note |
|---|---|---|---|
| CEMENT | Portland cement 50 kg, ready-mix plaster, sand | 8–15% | bulk, thin margin |
| STEEL | RB9, DB12, DB16 rebar, box steel, tie wire, wire mesh | 7–15% | bulk, thin margin |
| BLOCK | clay brick, lightweight block, concrete block, piles | 12–20% | very large quantities |
| TILE | floor and wall tiles, **tile adhesive**, **grout**, trims | 25–35% | |
| SANITARY | toilet, basin, tap, shower, bidet spray | 28–35% | big ticket, 1–2 units |
| PIPE | PVC pipe ½″, 1″, 4″, **elbows**, **tees**, **PVC glue** | 18–40% | |
| PAINT | exterior and interior paint 9 L, **primer**, **rollers**, brushes | 30–45% | |
| ROOF | roof tiles, metal sheet, insulation, gypsum board | 16–30% | |
| TOOL | hammer, tape, trowel, level, drill, cutting discs | 25–45% | high margin, small quantities |
| ELECTRICAL | THW and VAF cable, sockets, switches, breakers, LED | 22–40% | |

List prices rise 3% every January (2025, 2026). ERP gives a dealer discount: 7% to hardware
stores, 3% to contractors. POS and LINE sell at list price.

### Who buys, how

The customer type comes from Customer 360's real customers.

| Type | Customers who bought | Habit in the data | Orders | Revenue |
|---|---|---|---|---|
| Hardware store | 979 | buys **steadily** every month, wide range, large quantities (for resale) | 23,704 | 686 M (55%) |
| Contractor | 797 | buys in **projects**: 2–6 busy months, then quiet gaps. Structure first (cement, steel, blocks, roof), finishing last (tiles, paint, sanitary, electrical) | 18,507 | 538 M (43%) |
| Homeowner | 741 | buys **rarely and small**; half of them have one 2-month renovation burst | 3,210 | 11 M (1%) |

Plus 3,519 walk-in POS sales with no member ID (about 1% of revenue): sales that cannot be tied to
any customer.

**Where an order is placed.** A customer can only buy through a system they are registered in,
from the date they registered. Businesses put most orders on ERP credit (weight 6 : POS 3 :
LINE 1); homeowners use POS (8) or LINE (2). A customer registered **twice in one system** has
orders split between the two records, just like in real life.

**New customers.** 641 customers registered during the 30 months, so they start buying part-way:
these are the cohorts for Step 6.

## The planted patterns (what later steps must find)

| # | Pattern | How it was planted | Found in step | Check |
|---|---|---|---|---|
| P1 | **Rainy-season dip** | orders × 0.70–0.80 June–October; peak in March (× 1.20) | 3 | monthly revenue, same month last year |
| P2 | **Growth per customer, eaten by lost customers** | + 5% a year in order rate, + 3% a year in prices, but more customers stop than join | 3 | year-on-year revenue: up in 2025, flat to down in 2026 |
| P3 | **Revenue is concentrated** | customer size is log-normal | 3, 4 | top 20% of customers ≈ 64% of revenue |
| P4 | **Three buying habits** | steady stores, project-based contractors, rare homeowners | 4, 5 | segments and clusters should separate them |
| P5 | **Contractor phases** | structure categories first, finishing categories last in each project | 7 | category order within a customer's history |
| P6 | **Bought together** | when the anchor is in the basket, the companion is added with the probability shown below | 7 | lift ≈ 4 for every rule |
| P7 | **Cross-sell gap** | 29% of customers buy tile adhesive and grout **elsewhere**; 21% buy primer elsewhere | 7 | next-best-product list should name them |
| P8 | **Customers who stop** | each month a chance of stopping for good: homeowner 2.0%, contractor 1.4%, hardware store 1.0% | 6; project 3 | 938 customers stop before the snapshot |
| P9 | **Early drop-off** | new customers are 4× as likely to stop in their first 3 months | 6 | cohort curve falls fast, then flattens |
| P10 | **Warning signs before stopping** | in the last 3 months before stopping, order rate × 0.70 → 0.45 → 0.25 and smaller baskets; invoices paid 20 days later than usual | project 3 | churn features |
| P11 | **Late payers** | 70% prompt (≈ 2 days early), 25% slow (≈ 15 days late), 5% bad (≈ 45 days late) | 3; project 3 | days late per customer |

Bundle rules (P6):

| Anchor | Companion (probability) |
|---|---|
| Floor or wall tiles (TIL01–03) | tile adhesive TIL04 (0.70), grout TIL05 (0.55) |
| Portland cement (CEM01) | DB12 rebar STL02 (0.45), concrete block BLK03 (0.35) |
| PVC pipe (PIP01–03) | elbow PIP04 (0.75), tee PIP05 (0.50), PVC glue PIP06 (0.60) |
| Paint (PNT01–02) | primer PNT03 (0.60), roller PNT04 (0.50), brush PNT05 (0.30) |

Measured in the generated orders (confidence = share of anchor orders that also have the companion):

| Rule | Confidence | Lift | Control: paint → hammer |
|---|---|---|---|
| tiles → adhesive | 0.51 | 4.5 | confidence 0.03, lift 0.9 (no link, as expected) |
| tiles → grout | 0.41 | 4.4 | |
| cement → DB12 rebar | 0.50 | 3.9 | |
| cement → concrete block | 0.40 | 4.2 | |
| pipe → elbow | 0.75 | 3.9 | |
| paint → primer | 0.49 | 4.8 | |

Confidence is below the planted probability because some customers buy the companion elsewhere
(P7). Of tile buyers, 93% of "normal" customers have bought adhesive here at least once, against
26% of the customers planted with the gap: the signal Step 7 should pick up.

## Findings (about the data, before any analysis)

- **Customer 360's mistakes are already visible.** The 2,517 real customers who bought appear as
  **2,962** Customer 360 IDs, because a missed match splits one customer into two or three IDs.
  Each piece looks smaller and less frequent than the real customer. Step 3 measures how much this
  changes the segments.
- **Number of customers ≠ value.** Homeowners are 29% of buying customers but 1% of revenue. A
  segmentation by count alone would put the effort in the wrong place.
- **The rainy-season dip is large** (about −40% from March to September), so "has not bought for
  two months" means something different in August than in March.
- **One third of customers stop buying within the 30 months**, mostly homeowners. That is the
  label for the churn project.
- **Revenue stopped growing in 2026.** January–June 2026 is about 4% below the same months of 2025,
  although each remaining customer buys more and prices rose 3%: lost customers outweigh new ones.
  That is the business case for the churn project.

## Decisions

| Decision | Why |
|---|---|
| Sales recorded against source IDs, joined through Customer 360's `customer_xref.csv` | This is how a real team would get customer history; it carries the matching errors into the analysis honestly |
| Customer 360's files copied into this repo | The project runs on its own, and the inputs are fixed even if Customer 360 changes |
| Amounts before VAT, list prices +3% a year | Simple and close to how distributors report |
| The planted patterns listed openly | Proves the method on known answers; nobody can say the results were tuned in secret |
| Answer key kept apart in `data/truth/` | It is never read by the analysis, only by checks |
| Raw files committed to git (≈ 10 MB) | Reviewers can open the data without running anything, and `git diff` proves the generator is reproducible |

## Next step

Step 3: build a star schema (customers, products, orders, order lines), explore revenue,
seasonality and concentration, and measure how Customer 360's matching errors change the
customer counts.
