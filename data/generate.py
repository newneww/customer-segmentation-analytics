"""Generate 30 months of sales (2024-01 to 2026-06) for BuildMart Supply's customers.

BuildMart Supply is a FICTIONAL building-materials distributor. Every row is synthetic.

Inputs (copied from the Customer 360 project, see data/customer360/README.md):
  customers_true.csv   the 3,000 real customers and their type
  customer_truth.csv   source record (ERP code / POS member ID / LINE user ID) -> real customer
  customer_xref.csv    source record -> Customer 360's customer ID (its answer, mistakes included)
  pos_branches.csv     POS member ID -> home branch

Outputs:
  data/raw/products.csv        60 SKUs in 10 categories, with list price and unit cost
  data/raw/orders.csv          one row per order, recorded against a SOURCE ID, like the real systems
  data/raw/order_lines.csv     one row per product in an order
  data/raw/erp_invoices.csv    credit invoices for ERP orders: due date and the date they were paid
  data/truth/customer_behaviour.csv   answer key: the behaviour planted for each real customer.
                                      For checking the analysis only, never as an input to it.

Every planted pattern is listed in docs/01_data_design.md. Fixed seed: same files every run.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parent
IN = ROOT / "customer360"
RAW = ROOT / "raw"
TRUTH = ROOT / "truth"

START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2026-06-30")          # data snapshot date
MONTHS = pd.period_range("2024-01", "2026-06", freq="M")

rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------- products
# (sku, name, category, unit, list price THB, margin, base qty per line, base draw weight)
# base draw weight: how often the item is picked on its own. Companion items (adhesive, grout,
# fittings, glue, primer, rollers) are mostly added by the bundle rules further down.
PRODUCTS = [
    # CEMENT ปูน (thin margin, heavy, bought in bulk)
    ("CEM01", "ปูนซีเมนต์ปอร์ตแลนด์ 50 กก.", "CEMENT", "ถุง", 165, 0.08, 20, 10),
    ("CEM02", "ปูนซีเมนต์ผสม 50 กก.", "CEMENT", "ถุง", 135, 0.09, 20, 6),
    ("CEM03", "ปูนฉาบสำเร็จรูป 50 กก.", "CEMENT", "ถุง", 120, 0.12, 15, 5),
    ("CEM04", "ปูนก่อสำเร็จรูป 50 กก.", "CEMENT", "ถุง", 110, 0.12, 15, 4),
    ("CEM05", "ปูนเทปรับระดับ 25 กก.", "CEMENT", "ถุง", 185, 0.15, 6, 2),
    ("CEM06", "ทรายหยาบ (คิว)", "CEMENT", "คิว", 650, 0.10, 3, 3),
    # STEEL เหล็ก
    ("STL01", "เหล็กเส้นกลม RB9 10 ม.", "STEEL", "เส้น", 115, 0.07, 40, 6),
    ("STL02", "เหล็กข้ออ้อย DB12 10 ม.", "STEEL", "เส้น", 260, 0.07, 30, 6),
    ("STL03", "เหล็กข้ออ้อย DB16 10 ม.", "STEEL", "เส้น", 460, 0.07, 15, 3),
    ("STL04", "เหล็กกล่อง 2x4 นิ้ว 6 ม.", "STEEL", "เส้น", 350, 0.09, 10, 3),
    ("STL05", "ลวดผูกเหล็ก", "STEEL", "กก.", 85, 0.15, 5, 3),
    ("STL06", "ตะแกรงเหล็กไวร์เมช", "STEEL", "ม้วน", 1200, 0.10, 3, 2),
    # BLOCK อิฐ/บล็อก
    ("BLK01", "อิฐมอญ", "BLOCK", "ก้อน", 1.3, 0.15, 1500, 4),
    ("BLK02", "อิฐมวลเบา 7.5 ซม.", "BLOCK", "ก้อน", 24, 0.14, 300, 6),
    ("BLK03", "คอนกรีตบล็อก", "BLOCK", "ก้อน", 7, 0.15, 500, 4),
    ("BLK04", "บล็อกช่องลม", "BLOCK", "ก้อน", 15, 0.20, 50, 2),
    ("BLK05", "แผ่นทางเท้า 40x40", "BLOCK", "แผ่น", 35, 0.20, 40, 2),
    ("BLK06", "เสาเข็มสี่เหลี่ยม 3 ม.", "BLOCK", "ต้น", 520, 0.12, 10, 1),
    # TILE กระเบื้อง (incl. what you need to lay tiles)
    ("TIL01", "กระเบื้องปูพื้น 60x60", "TILE", "กล่อง", 320, 0.25, 15, 8),
    ("TIL02", "กระเบื้องผนัง 30x60", "TILE", "กล่อง", 250, 0.25, 12, 6),
    ("TIL03", "กระเบื้องแกรนิตโต้ 60x60", "TILE", "กล่อง", 550, 0.27, 10, 4),
    ("TIL04", "กาวซีเมนต์ปูกระเบื้อง 20 กก.", "TILE", "ถุง", 180, 0.30, 8, 0.6),
    ("TIL05", "ยาแนว 1 กก.", "TILE", "ถุง", 75, 0.35, 6, 0.5),
    ("TIL06", "คิ้วกระเบื้อง PVC", "TILE", "เส้น", 45, 0.35, 10, 1),
    # SANITARY สุขภัณฑ์ (big ticket, few units)
    ("SAN01", "ชักโครกชิ้นเดียว", "SANITARY", "ชุด", 4500, 0.28, 1, 4),
    ("SAN02", "อ่างล้างหน้า", "SANITARY", "ชุด", 1800, 0.28, 1, 4),
    ("SAN03", "ก๊อกน้ำ", "SANITARY", "ตัว", 450, 0.32, 2, 6),
    ("SAN04", "ฝักบัวอาบน้ำ", "SANITARY", "ชุด", 900, 0.30, 1, 5),
    ("SAN05", "สายฉีดชำระ", "SANITARY", "ชุด", 350, 0.35, 2, 6),
    ("SAN06", "ท่อน้ำทิ้งอ่างล้างหน้า", "SANITARY", "ชุด", 220, 0.35, 2, 3),
    # PIPE ท่อ
    ("PIP01", "ท่อ PVC 1/2 นิ้ว 4 ม.", "PIPE", "เส้น", 55, 0.20, 20, 7),
    ("PIP02", "ท่อ PVC 1 นิ้ว 4 ม.", "PIPE", "เส้น", 95, 0.20, 15, 6),
    ("PIP03", "ท่อ PVC 4 นิ้ว 4 ม.", "PIPE", "เส้น", 420, 0.18, 6, 3),
    ("PIP04", "ข้องอ PVC 90 องศา", "PIPE", "ตัว", 12, 0.40, 20, 0.6),
    ("PIP05", "สามทาง PVC", "PIPE", "ตัว", 18, 0.40, 10, 0.5),
    ("PIP06", "กาวทาท่อ PVC", "PIPE", "กระป๋อง", 65, 0.40, 3, 0.5),
    # PAINT สี
    ("PNT01", "สีน้ำอะคริลิกภายนอก 9 ลิตร", "PAINT", "ถัง", 1650, 0.30, 3, 7),
    ("PNT02", "สีน้ำอะคริลิกภายใน 9 ลิตร", "PAINT", "ถัง", 1150, 0.30, 3, 7),
    ("PNT03", "สีรองพื้นปูนใหม่ 9 ลิตร", "PAINT", "ถัง", 1250, 0.32, 2, 0.6),
    ("PNT04", "ลูกกลิ้งทาสี", "PAINT", "อัน", 120, 0.40, 2, 0.5),
    ("PNT05", "แปรงทาสี", "PAINT", "อัน", 45, 0.45, 3, 1),
    ("PNT06", "ทินเนอร์", "PAINT", "แกลลอน", 160, 0.30, 2, 2),
    # ROOF หลังคา
    ("ROF01", "กระเบื้องหลังคาลอนคู่", "ROOF", "แผ่น", 55, 0.18, 100, 5),
    ("ROF02", "เมทัลชีท", "ROOF", "เมตร", 180, 0.16, 60, 5),
    ("ROF03", "ครอบหลังคา", "ROOF", "แผ่น", 40, 0.22, 20, 3),
    ("ROF04", "ฉนวนกันความร้อน", "ROOF", "ม้วน", 1200, 0.20, 4, 2),
    ("ROF05", "สกรูยึดหลังคา", "ROOF", "กล่อง", 250, 0.30, 3, 2),
    ("ROF06", "แผ่นยิปซัมฝ้า", "ROOF", "แผ่น", 160, 0.22, 30, 3),
    # TOOL เครื่องมือ (high margin, small qty)
    ("TOL01", "ค้อนหงอน", "TOOL", "อัน", 250, 0.35, 1, 4),
    ("TOL02", "ตลับเมตร 5 ม.", "TOOL", "อัน", 150, 0.40, 2, 5),
    ("TOL03", "เกรียงฉาบปูน", "TOOL", "อัน", 90, 0.40, 2, 5),
    ("TOL04", "ระดับน้ำ", "TOOL", "อัน", 220, 0.38, 1, 3),
    ("TOL05", "สว่านไฟฟ้า", "TOOL", "เครื่อง", 1890, 0.25, 1, 2),
    ("TOL06", "ใบตัดเหล็ก 4 นิ้ว", "TOOL", "ใบ", 35, 0.45, 10, 5),
    # ELECTRICAL ไฟฟ้า
    ("ELE01", "สายไฟ THW 2.5 ตร.มม. 100 ม.", "ELECTRICAL", "ม้วน", 1350, 0.22, 2, 5),
    ("ELE02", "สายไฟ VAF 2x1.5 ตร.มม. 100 ม.", "ELECTRICAL", "ม้วน", 1100, 0.22, 2, 5),
    ("ELE03", "ปลั๊กกราวด์คู่", "ELECTRICAL", "ตัว", 95, 0.35, 6, 5),
    ("ELE04", "สวิตช์ไฟ", "ELECTRICAL", "ตัว", 55, 0.38, 6, 5),
    ("ELE05", "เบรกเกอร์ลูกย่อย", "ELECTRICAL", "ตัว", 180, 0.30, 4, 3),
    ("ELE06", "หลอด LED 9W", "ELECTRICAL", "หลอด", 79, 0.40, 10, 5),
]
CATEGORIES = ["CEMENT", "STEEL", "BLOCK", "TILE", "SANITARY", "PIPE", "PAINT", "ROOF", "TOOL",
              "ELECTRICAL"]

# Bundle rules: when the anchor is in the basket, add each companion with this probability.
BUNDLES = {
    "tile_setting": ({"TIL01", "TIL02", "TIL03"}, [("TIL04", 0.70), ("TIL05", 0.55)]),
    "structure":    ({"CEM01"},                   [("STL02", 0.45), ("BLK03", 0.35)]),
    "plumbing":     ({"PIP01", "PIP02", "PIP03"}, [("PIP04", 0.75), ("PIP05", 0.50), ("PIP06", 0.60)]),
    "painting":     ({"PNT01", "PNT02"},          [("PNT03", 0.60), ("PNT04", 0.50), ("PNT05", 0.30)]),
}
GAP_RATE = 0.03   # chance of a companion for a customer who buys it elsewhere (planted gap)

# What each customer type buys: share of item picks per category.
CAT_WEIGHTS = {
    "HARDWARE_STORE":   [14, 12, 10, 10, 7, 12, 10, 7, 8, 10],
    "CONTRACTOR_BUILD": [25, 22, 18, 1, 1, 10, 1, 12, 5, 5],     # structure phase of a project
    "CONTRACTOR_FINISH": [6, 2, 2, 22, 15, 10, 20, 3, 5, 15],    # finishing phase
    "HOMEOWNER":        [4, 1, 1, 12, 14, 12, 22, 2, 16, 16],
}

# Rainy season (June to October) slows building work. Peak in the dry season (March).
SEASON = {1: 1.05, 2: 1.10, 3: 1.20, 4: 0.95, 5: 1.10, 6: 0.80, 7: 0.75, 8: 0.75, 9: 0.70,
          10: 0.80, 11: 1.00, 12: 0.95}
PRICE_RISE = {2024: 1.00, 2025: 1.03, 2026: 1.06}   # list prices go up 3% each January
DEALER_DISCOUNT = {"HARDWARE_STORE": 0.07, "CONTRACTOR": 0.03, "HOMEOWNER": 0.0}  # ERP only

# Monthly chance that a customer stops buying for good. New customers are 4x as likely to
# stop in their first 3 months (most of a cohort's drop happens early).
CHURN_HAZARD = {"HARDWARE_STORE": 0.010, "CONTRACTOR": 0.014, "HOMEOWNER": 0.020}
EARLY_CHURN_X = 4
DECLINE = [0.25, 0.45, 0.70]   # order-rate multiplier 1, 2, 3 months before the stop


def products_table() -> pd.DataFrame:
    p = pd.DataFrame(PRODUCTS, columns=["sku", "product_name", "category", "unit",
                                        "list_price_thb", "margin", "base_qty", "draw_weight"])
    p["unit_cost_thb"] = (p["list_price_thb"] * (1 - p["margin"])).round(2)
    return p


def load_customers() -> tuple[pd.DataFrame, pd.DataFrame]:
    true = pd.read_csv(IN / "customers_true.csv", encoding="utf-8-sig", dtype=str)
    truth = pd.read_csv(IN / "customer_truth.csv", encoding="utf-8-sig", dtype=str)
    xref = pd.read_csv(IN / "customer_xref.csv", encoding="utf-8-sig", dtype=str)
    branch = pd.read_csv(IN / "pos_branches.csv", encoding="utf-8-sig", dtype=str)
    rec = (truth.merge(xref[["source_id", "record_date"]], on="source_id", how="left")
                .merge(branch.rename(columns={"member_id": "source_id"}), on="source_id", how="left"))
    rec["record_date"] = pd.to_datetime(rec["record_date"])
    return true, rec.sort_values(["true_customer_id", "source", "source_id"]).reset_index(drop=True)


# ---------------------------------------------------------------- one customer's life
def plan_customer(cid: str, ctype: str, recs: pd.DataFrame) -> dict:
    """Decide the behaviour of one customer: size, when they start and stop, gaps, payer type."""
    first = max(START, recs["record_date"].min())
    size = float(np.exp(rng.normal(0, 0.8)))                    # a few big customers, many small
    is_new = recs["record_date"].min() >= START
    start_m = MONTHS.get_loc(first.to_period("M")) if first <= END else None
    churn_m = None
    if start_m is not None:
        for m in range(start_m, len(MONTHS)):
            h = CHURN_HAZARD[ctype] * (EARLY_CHURN_X if is_new and m - start_m < 3 else 1)
            if m > start_m and rng.random() < h:
                churn_m = m
                break
    plan = {
        "true_customer_id": cid, "customer_type": ctype, "size_factor": round(size, 3),
        "first_active": first.date() if start_m is not None else None,
        "is_new_in_window": bool(is_new),
        "churn_month": str(MONTHS[churn_m]) if churn_m is not None else "",
        "skips_tile_setting": bool(rng.random() < 0.30),
        "skips_primer": bool(rng.random() < 0.20),
        "payer_type": rng.choice(["prompt", "slow", "bad"], p=[0.70, 0.25, 0.05]),
        "_start_m": start_m, "_churn_m": churn_m,
    }
    # month-by-month rate and basket mix
    n = len(MONTHS)
    rate = np.zeros(n)
    mix = [ctype if ctype != "CONTRACTOR" else "CONTRACTOR_FINISH"] * n   # small jobs between projects
    projects = 0
    if ctype == "HARDWARE_STORE":
        rate[:] = 0.9 * size ** 0.4
    elif ctype == "CONTRACTOR":
        m = 0 if start_m is None else start_m - int(rng.integers(0, 4))
        rate[:] = 0.08                                            # between projects
        while m < n:
            m += int(rng.geometric(0.30))                         # idle gap
            length = int(rng.integers(2, 7))
            build = max(1, round(length * 0.6))
            for k in range(length):
                if 0 <= m + k < n:
                    rate[m + k] = 1.6 * size ** 0.4
                    mix[m + k] = "CONTRACTOR_BUILD" if k < build else "CONTRACTOR_FINISH"
            projects += 1
            m += length
    else:  # HOMEOWNER: rare small buys, sometimes one renovation burst
        rate[:] = 0.12
        if start_m is not None and rng.random() < 0.5:
            r = int(rng.integers(start_m, n))
            plan["renovation_month"] = str(MONTHS[r])
            rate[r:r + 2] = 2.0
    plan["n_projects"] = projects if ctype == "CONTRACTOR" else ""
    plan.setdefault("renovation_month", "")
    plan["_rate"], plan["_mix"] = rate, mix
    return plan


def pick_items(segment: str, n_items: int, plan: dict, sku_by_cat: dict) -> list[str]:
    w = np.array(CAT_WEIGHTS[segment], dtype=float)
    cats = rng.choice(CATEGORIES, size=n_items, p=w / w.sum())
    basket: list[str] = []
    for c in cats:
        skus, wt = sku_by_cat[c]
        basket.append(rng.choice(skus, p=wt))
    for rule, (anchors, companions) in BUNDLES.items():
        if anchors & set(basket):
            gap = (rule == "tile_setting" and plan["skips_tile_setting"]) or \
                  (rule == "painting" and plan["skips_primer"])
            for sku, p in companions:
                if gap and sku in {"TIL04", "TIL05", "PNT03"}:
                    p = GAP_RATE
                if rng.random() < p:
                    basket.append(sku)
    return list(dict.fromkeys(basket))   # unique, keep order


CHANNEL_PREF = {"business": {"ERP": 6, "POS": 3, "LINE": 1},   # big orders on ERP credit
                "HOMEOWNER": {"ERP": 0, "POS": 8, "LINE": 2}}


def choose_record(ctype: str, live: list[dict]) -> dict:
    """Pick which of the customer's source records the order is placed under.

    A customer with two records in one system (registered twice) has orders split between them.
    """
    pref = CHANNEL_PREF["HOMEOWNER" if ctype == "HOMEOWNER" else "business"]
    w = np.array([pref[r["source"]] for r in live], dtype=float)
    return live[int(rng.choice(len(live), p=w / w.sum()))]


def random_day(month: pd.Period) -> pd.Timestamp:
    return month.start_time + pd.Timedelta(days=int(rng.integers(0, month.days_in_month)))


# ---------------------------------------------------------------- main
def main() -> None:
    RAW.mkdir(exist_ok=True)
    TRUTH.mkdir(exist_ok=True)
    products = products_table()
    price = dict(zip(products["sku"], products["list_price_thb"]))
    base_qty = dict(zip(products["sku"], products["base_qty"]))
    sku_by_cat = {}
    for c, g in products.groupby("category"):
        sku_by_cat[c] = (g["sku"].to_numpy(), (g["draw_weight"] / g["draw_weight"].sum()).to_numpy())
    branches = sorted(pd.read_csv(IN / "pos_branches.csv", encoding="utf-8-sig")["branch"].unique())

    true, rec = load_customers()
    ctypes = true.set_index("true_customer_id")["customer_type"]
    orders, lines, plans = [], [], []

    def add_order(date, channel, source_id, branch, ctype, items, plan, decline=1.0):
        oid = len(orders)
        if channel == "POS":
            pay = rng.choice(["CASH", "QR", "CARD"], p=[0.45, 0.40, 0.15])
        else:
            pay = "CREDIT" if channel == "ERP" else "TRANSFER"
        orders.append((oid, date, channel, source_id, branch, pay, ctype, plan))
        mult = {"HARDWARE_STORE": 2.0, "CONTRACTOR": 2.5, "HOMEOWNER": 0.6}[ctype]
        size = plan["size_factor"] if plan else 1.0
        disc = DEALER_DISCOUNT[ctype] if channel == "ERP" else 0.0
        for i, sku in enumerate(items, 1):
            q = base_qty[sku] * mult * size ** 0.6 * decline * np.exp(rng.normal(0, 0.4))
            q = max(1, int(round(q)))
            unit = round(price[sku] * PRICE_RISE[date.year], 2)
            lines.append((oid, i, sku, q, unit, disc, round(q * unit * (1 - disc), 2)))

    for cid, recs in rec.groupby("true_customer_id", sort=True):
        ctype = ctypes[cid]
        plan = plan_customer(cid, ctype, recs)
        plans.append(plan)
        if plan["_start_m"] is None:
            continue
        records = recs[["source", "source_id", "record_date", "branch"]].to_dict("records")
        stop = plan["_churn_m"] if plan["_churn_m"] is not None else len(MONTHS)
        n_items = {"HARDWARE_STORE": 2.2, "CONTRACTOR": 1.5, "HOMEOWNER": 0.8}[ctype]
        for m in range(plan["_start_m"], stop):
            month = MONTHS[m]
            years = (m / 12)
            before_stop = stop - m                     # months left before the customer stops
            decline = DECLINE[before_stop - 1] if plan["_churn_m"] and before_stop <= 3 else 1.0
            lam = plan["_rate"][m] * SEASON[month.month] * (1 + 0.05 * years) * decline
            for _ in range(rng.poisson(lam)):
                date = random_day(month)
                live = [r for r in records if r["record_date"] <= date]
                if not live:
                    continue
                r = choose_record(ctype, live)
                if r["source"] == "ERP" and date.dayofweek == 6:
                    date = date - pd.Timedelta(days=1)        # sales office closed on Sunday
                branch = (r["branch"] if rng.random() < 0.9 else rng.choice(branches)) \
                    if r["source"] == "POS" else ""
                k = 1 + rng.poisson(n_items * (0.7 if decline < 1 else 1))
                items = pick_items(plan["_mix"][m], k, plan, sku_by_cat)
                add_order(date, r["source"], r["source_id"], branch, ctype, items, plan,
                          decline=0.7 if decline < 1 else 1.0)

    # walk-in buyers who are not members: no ID, small baskets, about 1 a day per branch
    walk_in = {"size_factor": 1.0, "skips_tile_setting": False, "skips_primer": False}
    for m, month in enumerate(MONTHS):
        for b in branches:
            for _ in range(rng.poisson(15 * SEASON[month.month])):
                items = pick_items("HOMEOWNER", 1 + rng.poisson(0.5), walk_in, sku_by_cat)
                add_order(random_day(month), "POS", "", b, "HOMEOWNER", items, walk_in)

    # ---- order IDs in date order, like the real systems would number them
    o = pd.DataFrame(orders, columns=["_oid", "order_date", "channel", "source_id", "branch",
                                      "payment_method", "_ctype", "_plan"])
    o = o.sort_values(["order_date", "channel", "_oid"], kind="stable").reset_index(drop=True)
    prefix = o["channel"].map({"ERP": "SO", "POS": "RC", "LINE": "LN"})
    o["order_id"] = prefix + "-" + (o.groupby("channel").cumcount() + 1).astype(str).str.zfill(6)
    id_map = dict(zip(o["_oid"], o["order_id"]))

    ln = pd.DataFrame(lines, columns=["_oid", "line_no", "sku", "qty", "unit_price_thb",
                                      "discount_pct", "net_amount_thb"])
    ln["order_id"] = ln["_oid"].map(id_map)
    ln["_rank"] = ln["_oid"].map(dict(zip(o["_oid"], o.index)))
    ln = ln.sort_values(["_rank", "line_no"])[["order_id", "line_no", "sku", "qty",
                                                "unit_price_thb", "discount_pct", "net_amount_thb"]]

    # ---- ERP credit invoices: 30 days, paid late by some customers, worse before they stop
    erp = o[o["channel"] == "ERP"].copy()
    totals = ln.groupby("order_id")["net_amount_thb"].sum()
    inv = []
    for _, r in erp.iterrows():
        plan = r["_plan"]
        due = r["order_date"] + pd.Timedelta(days=30)
        late = {"prompt": rng.normal(-2, 3), "slow": rng.normal(15, 8),
                "bad": rng.normal(45, 15)}[plan["payer_type"]]
        if plan["_churn_m"] is not None and \
                plan["_churn_m"] - MONTHS.get_loc(r["order_date"].to_period("M")) <= 4:
            late += 20                                         # cash trouble before they stop
        paid = due + pd.Timedelta(days=int(round(max(late, -25))))
        inv.append((r["order_id"].replace("SO", "INV"), r["order_id"], r["source_id"],
                    r["order_date"].date(), due.date(), round(totals[r["order_id"]], 2),
                    paid.date() if paid <= END else None))
    inv = pd.DataFrame(inv, columns=["invoice_id", "order_id", "erp_code", "invoice_date",
                                     "due_date", "amount_thb", "paid_date"])

    # ---- write
    out_o = o[["order_id", "order_date", "channel", "source_id", "branch", "payment_method"]].copy()
    out_o["order_date"] = out_o["order_date"].dt.date
    products.drop(columns=["margin", "base_qty", "draw_weight"]).to_csv(
        RAW / "products.csv", index=False, encoding="utf-8-sig")
    out_o.to_csv(RAW / "orders.csv", index=False, encoding="utf-8-sig")
    ln.to_csv(RAW / "order_lines.csv", index=False, encoding="utf-8-sig")
    inv.to_csv(RAW / "erp_invoices.csv", index=False, encoding="utf-8-sig")
    beh = pd.DataFrame([{k: v for k, v in p.items() if not k.startswith("_")} for p in plans])
    beh.to_csv(TRUTH / "customer_behaviour.csv", index=False, encoding="utf-8-sig")

    member = out_o["source_id"] != ""
    print(f"products      {len(products):>8,}")
    print(f"orders        {len(out_o):>8,}   (ERP {sum(out_o.channel == 'ERP'):,}, "
          f"POS {sum(out_o.channel == 'POS'):,}, LINE {sum(out_o.channel == 'LINE'):,})")
    print(f"  walk-in, no customer ID {(~member).sum():>6,}")
    print(f"order lines   {len(ln):>8,}")
    print(f"ERP invoices  {len(inv):>8,}   (unpaid at {END.date()}: {inv.paid_date.isna().sum():,})")
    print(f"revenue THB   {ln.net_amount_thb.sum():>14,.0f}")
    buyers = {id(r["_plan"]) for _, r in o.iterrows() if r["source_id"]}
    print(f"real customers who bought   {len(buyers):,} of {len(beh):,} "
          f"({(beh['churn_month'] != '').sum():,} stop buying before {END.date()})")


if __name__ == "__main__":
    main()
