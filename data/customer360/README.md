# Inputs from Customer 360

Copied from [newneww/customer-360-data-pipeline](https://github.com/newneww/customer-360-data-pipeline)
at commit `261afad`, so this project runs without the other repo. All data is synthetic.

| File | Where it comes from in Customer 360 |
|---|---|
| `customers_true.csv` | `data/truth/customers_true.csv` (answer key: the 3,000 real customers) |
| `customer_truth.csv` | `data/truth/customer_truth.csv` (answer key: source record → real customer) |
| `customer_xref.csv` | `data/output/customer_xref.csv`, made by `python -m pipeline.run` (Customer 360's own answer) |
| `pos_branches.csv` | `member_id` and `branch` columns of `data/raw/pos_members.csv` |

Only `customer_xref.csv` may be used by the analysis. The two truth files are for the generator
and for checking results.

To refresh after Customer 360 changes:

```bash
# inside a clone of customer-360-data-pipeline
python data/generate.py && python -m pipeline.run
cp data/truth/customers_true.csv data/truth/customer_truth.csv data/output/customer_xref.csv \
   ../customer-segmentation-analytics/data/customer360/
cut -d, -f1,4 data/raw/pos_members.csv > ../customer-segmentation-analytics/data/customer360/pos_branches.csv
```
