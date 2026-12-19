from datetime import datetime

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy import text

from db import engine

app = FastAPI(title="Digikala Price Tracker API")

QUERY = """
WITH ranked AS (
    SELECT product_id, price, scraped_at,
           ROW_NUMBER() OVER (
               PARTITION BY product_id
               ORDER BY scraped_at DESC, id DESC
           ) AS rn
    FROM price_history
)
SELECT p.name,
       p.sku,
       curr.price      AS today_price,
       prev.price      AS prev_price,
       curr.scraped_at AS scraped_at
FROM digikala_product p
JOIN ranked curr ON p.id = curr.product_id AND curr.rn = 1
LEFT JOIN ranked prev ON p.id = prev.product_id AND prev.rn = 2
ORDER BY curr.price DESC
LIMIT 20
"""


def fmt(value):
    return f"{value:,}" if value is not None else "—"


class ProductOut(BaseModel):
    name: str
    sku: str
    price: int
    prev_price: int | None = None
    scraped_at: datetime


@app.get("/", response_class=HTMLResponse)
def home():
    with engine.connect() as conn:
        rows = conn.execute(text(QUERY)).fetchall()

    if not rows:
        return "<h2>Database is empty — run: python hard.py</h2>"

    trs = "".join(
        f"<tr><td>{r.name}</td>"
        f"<td>{r.today_price:,}</td>"
        f"<td>{fmt(r.prev_price)}</td>"
        f"<td>{r.sku}</td>"
        f"<td>{r.scraped_at:%Y-%m-%d %H:%M}</td></tr>"
        for r in rows
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Digikala Price Tracker</title>
</head>
<body style="font-family:Tahoma;padding:20px">
  <h2>Latest prices ({len(rows)})</h2>

  <table border="1" cellpadding="8" style="border-collapse:collapse">
    <tr style="background:#eee">
      <th>Name</th>
      <th>Today Price</th>
      <th>Previous Price</th>
      <th>SKU</th>
      <th>Scraped At</th>
    </tr>
    {trs}
  </table>

  <p>
    <a href="/products">JSON</a> |
    <a href="/docs">API Docs</a>
  </p>
</body>
</html>"""


@app.get("/products", response_model=list[ProductOut])
def products():
    with engine.connect() as conn:
        rows = conn.execute(text(QUERY)).fetchall()

    return [
        {
            "name": r.name,
            "sku": r.sku,
            "price": r.today_price,
            "prev_price": r.prev_price,
            "scraped_at": r.scraped_at,
        }
        for r in rows
    ]


@app.get("/count")
def count():
    with engine.connect() as conn:
        total = conn.execute(
            text("SELECT COUNT(*) FROM price_history")
        ).scalar()

    return {"rows": total}


@app.get("/exhaustive")
def exhaustive():
    with engine.connect() as conn:
        total = conn.execute(
            text("SELECT COUNT(*) FROM digikala_product")
        ).scalar()

    return {"products": total}