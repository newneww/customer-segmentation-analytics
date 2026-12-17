# วิธีรันเองทีละ step (ภาษาไทย)

คู่มือนี้สอนให้รันทุก step ของโปรเจคด้วยตัวเองบน **GitHub Codespaces** (คอมพิวเตอร์ในเบราว์เซอร์
ไม่ต้องติดตั้งอะไรลงเครื่อง) เขียนแบบเดียวกับคู่มือของโปรเจค Customer 360:

- **พิมพ์**: คำสั่งที่ต้องพิมพ์ใน Terminal
- **ควรเห็น**: ผลลัพธ์ที่ถูกต้อง ถ้าไม่ตรงให้ดูหัวข้อ "ถ้าเจอปัญหา" ท้ายแต่ละ step
- **ทำอะไร**: คำสั่งนี้ทำอะไร และทำไมต้องทำ

---

## ส่วนที่ 0: เตรียม Codespace (ทำครั้งเดียว)

### 0.1 สร้าง Codespace

1. เปิดหน้า repo: `github.com/newneww/customer-segmentation-analytics`
2. กดปุ่มสีเขียว **Code** → แท็บ **Codespaces** → **Create codespace on main**
3. รอ 2–3 นาที ระบบจะติดตั้ง Python 3.12 และ library ใน `requirements.txt` ให้เอง
4. ถ้าไม่เห็น Terminal ให้กด `` Ctrl + ` ``

### 0.2 เช็กว่าพร้อมใช้งาน

**พิมพ์:**
```bash
python --version
```
**ควรเห็น:** `Python 3.12.x`

**พิมพ์:**
```bash
pip list | grep -i -E "pandas|scikit-learn"
```
**ควรเห็น:** มี `pandas` และ `scikit-learn` พร้อมเลขเวอร์ชัน

### 0.3 ก่อนเริ่มทุกครั้ง

ดึงโค้ดล่าสุดมาก่อน (เมื่อมี step ใหม่ขึ้น `main`):

**พิมพ์:**
```bash
git pull
```
**ควรเห็น:** รายชื่อไฟล์ที่อัปเดต หรือ `Already up to date.`

เลิกใช้แล้วให้ **Stop codespace** ทุกครั้งที่ `github.com/codespaces` (ชั่วโมงฟรีมีจำกัด)

---

## Step 2: สร้างข้อมูลยอดขาย

> อ่านประกอบ: [Data design](01_data_design.md) อธิบายว่าข้อมูลออกแบบมาแบบนี้เพราะอะไร
> และมี **รายการ pattern ที่ฝังไว้** (P1–P11) ที่ step ต่อ ๆ ไปต้องหาให้เจอ

**เป้าหมาย:** สร้างยอดขาย 30 เดือน (ม.ค. 2024 – มิ.ย. 2026) ของลูกค้าชุดเดียวกับโปรเจค 1
พิสูจน์ว่ารันกี่ครั้งก็ได้ไฟล์เดิม และลองหา pattern ที่ฝังไว้ 2 อันด้วยตัวเอง

### 2.1 ดูวัตถุดิบจากโปรเจค 1

**พิมพ์:**
```bash
ls data/customer360/
```
**ควรเห็น:**
```
README.md  customer_truth.csv  customer_xref.csv  customers_true.csv  pos_branches.csv
```
**ทำอะไร:** ไฟล์เหล่านี้ copy มาจากโปรเจค 1 ตัวสำคัญคือ `customer_xref.csv`
(คำตอบของ Customer 360 ว่า ERP code / member ID / LINE ID แต่ละตัวเป็นลูกค้า ID ไหน)
ยอดขายในโปรเจคนี้บันทึกด้วย source ID เหมือนระบบจริง จึงต้องผ่านตารางนี้ก่อนถึงจะรู้ว่าเป็นลูกค้าคนไหน
ส่วนไฟล์ `*truth*` คือเฉลย ใช้สร้างข้อมูลและตรวจคำตอบเท่านั้น **ห้ามใช้ในการวิเคราะห์**

### 2.2 รันตัวสร้างข้อมูล

**พิมพ์:**
```bash
python data/generate.py
```
**ควรเห็น** (รอประมาณ 15 วินาที):
```
products            60
orders          48,940   (ERP 24,248, POS 19,868, LINE 4,824)
  walk-in, no customer ID  3,519
order lines    175,912
ERP invoices    24,248   (unpaid at 2026-06-30: 740)
revenue THB    1,244,912,149
real customers who bought   2,517 of 2,774 (938 stop buying before 2026-06-30)
```
**ทำอะไร:** ให้ลูกค้าแต่ละรายซื้อของตามนิสัยของประเภทตัวเอง
(ร้านวัสดุซื้อสม่ำเสมอ / ผู้รับเหมาซื้อเป็นช่วงโครงการ / เจ้าของบ้านนาน ๆ ครั้ง)
ใส่ฤดูกาล ลูกค้าที่หยุดซื้อ และการจ่ายเงินช้า แล้วเขียนไฟล์ลง `data/raw/` (ข้อมูลที่ใช้วิเคราะห์)
และ `data/truth/customer_behaviour.csv` (เฉลยพฤติกรรมที่ฝังไว้)

### 2.3 พิสูจน์ว่ารันซ้ำได้ไฟล์เดิม

**พิมพ์:**
```bash
git status
```
**ควรเห็น:** `nothing to commit, working tree clean`

**ทำอะไร:** ไฟล์ใน `data/raw/` ที่อยู่บน GitHub สร้างจากสคริปต์เดียวกัน ถ้ารันแล้ว git ไม่เห็นความต่าง
แปลว่าได้ไฟล์ **เหมือนเดิมทุกไบต์** เพราะสคริปต์ใช้ seed สุ่มคงที่ (`SEED = 42`)
นี่คือหลักฐานว่าผลวิเคราะห์ทุก step ใครรันก็ได้ตัวเลขเดียวกัน

### 2.4 ดูหน้าตาข้อมูล

**พิมพ์:**
```bash
head -4 data/raw/orders.csv data/raw/order_lines.csv
```
**ควรเห็น:**
```
==> data/raw/orders.csv <==
order_id,order_date,channel,source_id,branch,payment_method
SO-000001,2024-01-01,ERP,ERP100792,,CREDIT
SO-000002,2024-01-01,ERP,ERP100029,,CREDIT
SO-000003,2024-01-01,ERP,ERP100822,,CREDIT

==> data/raw/order_lines.csv <==
order_id,line_no,sku,qty,unit_price_thb,discount_pct,net_amount_thb
SO-000001,1,BLK01,2616,1.3,0.03,3298.78
SO-000002,1,TOL03,1,90.0,0.07,83.7
SO-000002,2,STL05,5,85.0,0.07,395.25
```
**ทำอะไร:** ข้อมูลแบ่งเป็น **หัวบิล** (`orders`: วันที่ ช่องทาง ใครซื้อ) กับ **รายการในบิล**
(`order_lines`: ซื้ออะไร กี่ชิ้น ราคาเท่าไร) เชื่อมกันด้วย `order_id`
สังเกตว่า `orders` ไม่มีชื่อลูกค้า มีแค่ `source_id`

### 2.5 หา pattern ที่ฝังไว้ด้วยตัวเอง

**พิมพ์:**
```bash
python
```
จะเห็น `>>>` แปลว่าอยู่ใน Python แล้ว พิมพ์ทีละบรรทัด (หรือ copy ทั้งก้อน):

```python
import pandas as pd
orders = pd.read_csv("data/raw/orders.csv", parse_dates=["order_date"])
lines = pd.read_csv("data/raw/order_lines.csv")
sales = lines.merge(orders, on="order_id")
sales["year"] = sales["order_date"].dt.year
sales["month"] = sales["order_date"].dt.month
table = sales.pivot_table(index="month", columns="year", values="net_amount_thb", aggfunc="sum") / 1e6
print(table.round(1))
```
**ควรเห็น** (ล้านบาท):
```
year   2024  2025  2026
month
1      39.0  47.4  44.3
2      44.8  51.4  49.1
3      52.5  51.5  50.1
...
9      29.3  29.1   NaN
...
```
**ทำอะไร:** `merge` เอาหัวบิลมาต่อกับรายการ แล้ว `pivot_table` ทำตารางแบบ PivotTable ใน Excel
(แถว = เดือน, คอลัมน์ = ปี) จะเห็น **P1 หน้าฝนยอดตก**: มีนาคมราว 50 ล้าน กันยายนราว 29 ล้าน

ต่อด้วยกฎ "ซื้อกระเบื้อง → ซื้อกาวปูกระเบื้อง" (**P6**):

```python
baskets = lines.groupby("order_id")["sku"].apply(set)
has_tile = baskets.apply(lambda s: bool(s & {"TIL01", "TIL02", "TIL03"}))
has_glue = baskets.apply(lambda s: "TIL04" in s)
confidence = (has_tile & has_glue).sum() / has_tile.sum()
lift = confidence / has_glue.mean()
print(f"tiles -> adhesive: confidence {confidence:.2f}, lift {lift:.1f}")
```
**ควรเห็น:** `tiles -> adhesive: confidence 0.51, lift 4.5`

**ทำอะไร:**
- `baskets` = ตะกร้าของแต่ละบิล (ชุดของ SKU ในบิลนั้น)
- **confidence** = บิลที่มีกระเบื้อง มีกาวด้วยกี่ % → 51%
- **lift** = confidence หารด้วย % ของบิลทั้งหมดที่มีกาว → 4.5 แปลว่า "คนซื้อกระเบื้องซื้อกาว
  บ่อยกว่าคนทั่วไป 4.5 เท่า" (lift = 1 แปลว่าไม่เกี่ยวกัน)

พิมพ์ `exit()` เพื่อออกจาก Python

### ถ้าเจอปัญหา

| อาการ | สาเหตุ | แก้ |
|---|---|---|
| `FileNotFoundError: .../customer360/...` | รันจากโฟลเดอร์อื่น หรือยังไม่ได้ `git pull` | `cd /workspaces/customer-segmentation-analytics` แล้ว `git pull` |
| `git status` เห็น `modified: data/raw/...` | เวอร์ชัน pandas/NumPy ต่างจากตอนสร้าง ทำให้เลขสุ่มต่าง | เช็ก `pip list`; ถ้าตัวเลขสรุปตรงกับข้อ 2.2 ถือว่าใช้ได้ แล้ว `git checkout data/` คืนไฟล์เดิม |
| ตัวเลขไม่ตรงคู่มือเลย | สคริปต์ถูกแก้ | `git diff data/generate.py` ดูว่าแก้อะไร |
| ค้างที่ `>>>` | ยังอยู่ใน Python | พิมพ์ `exit()` |
