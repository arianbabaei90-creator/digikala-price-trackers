
import time
from datetime import datetime
import schedule
import requests
from sqlalchemy import text

from db import engine

API_URL = "https://api.digikala.com/discovery/api/v2/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
}


def get_digikala_api(query="sumsong phone", page=1):
    data_list = []
    params = {"q": query, "page": page, "columns_per_page": 20}

   
    response = requests.get(API_URL, headers=HEADERS, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    for widget in data.get("data", {}).get("widgets", []):
        if widget.get("type") != "vertical_product_listing":
            continue

        for p in widget.get("data", {}).get("widgets", []):
            pd = p.get("data", {})
            name = pd.get("title_fa")
            sku = f"dkp-{pd['id']}" if pd.get("id") else None
            selling = pd.get("default_variant", {}).get("price", {}).get("selling_price")

            if name and sku and selling:
                data_list.append({
                    "title": name,
                    "price": int(selling),
                    "sku": sku,
                })
        break

    return data_list


def save(data_list):
    if not data_list:
        print("no data to save")
        return

    with engine.begin() as conn:
        for item in data_list:
            result = conn.execute(
                text("""
                    INSERT INTO digikala_product (name, sku)
                    VALUES (:name, :sku)
                    ON CONFLICT (sku) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id
                """),
                {"name": item["title"], "sku": item["sku"]},
            )
            product_id = result.fetchone()[0]

            conn.execute(
                text("""
                    INSERT INTO price_history (product_id, price, scraped_at)
                    VALUES (:product_id, :price, NOW())
                """),
                {"product_id": product_id, "price": item["price"]},
            )

    print(f"✅ {len(data_list)} products saved")


def update():
    print(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}] start")
    digikala=get_digikala_api()
    save(digikala)

    print("done")


if __name__ == "__main__":
    update()   
    schedule.every(48).hours.do(update)
    print("system is runinng...")
    while True:
        schedule.run_pending()
        time.sleep(60)