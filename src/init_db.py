from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
import pandas as pd
import os
import math
import time

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

admin_url = f"mysql+asyncmy://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/"
db_url = f"mysql+asyncmy://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

admin_engine = create_async_engine(admin_url, echo=True)
db_engine = create_async_engine(db_url, echo=True)

CATEGORY_CSV = "src/dataset/amazon_categories.csv"
PRODUCT_CSV = "src/dataset/amazon_products.csv"

def safe_float(value):
    try:
        if value in [None, "", "nan", "NaN"]:
            return 0.0
        f = float(value)
        return f if not math.isnan(f) else 0.0
    except:
        return 0.0


def safe_int(value):
    try:
        if value in [None, "", "nan", "NaN"]:
            return 0
        return int(float(value))  
    except:
        return 0

async def create_database_if_not_exists():
    async with admin_engine.begin() as conn:
        await conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"))

    async with db_engine.begin() as conn:
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS categories (
                id INT PRIMARY KEY,
                category_name VARCHAR(255) NOT NULL
            )
        """))
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS products (
                asin VARCHAR(20) PRIMARY KEY,
                title TEXT NOT NULL,
                imgUrl TEXT,
                productURL TEXT,
                stars FLOAT,
                reviews INT,
                price DECIMAL(10,2),
                listPrice DECIMAL(10,2),
                category_id INT,
                isBestSeller BOOLEAN,
                boughtInLastMonth INT,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """))

    categories_df = pd.read_csv(CATEGORY_CSV)
    async with db_engine.begin() as conn:
        result = await conn.execute(text("SELECT COUNT(*) FROM categories"))
        count = result.scalar()
        if count == 0:
            print(f"Inserting {len(categories_df)} categories in batches...")
            for i, chunk in enumerate(range(0, len(categories_df), 10000), start=1):
                start = time.time()
                batch = categories_df.iloc[chunk:chunk+10000]
                values = [
                    {"id": int(row["id"]), "category_name": row["category_name"]}
                    for _, row in batch.iterrows()
                ]
                await conn.execute(
                    text("INSERT INTO categories (id, category_name) VALUES (:id, :category_name)"),
                    values
                )
                end = time.time()
                print(f"✅ Batch {i} inserted in {end - start:.2f} seconds")

    products_df = pd.read_csv(PRODUCT_CSV)
    async with db_engine.begin() as conn:
        result = await conn.execute(text("SELECT COUNT(*) FROM products"))
        count = result.scalar()

        if count == 0:
            print(f"Inserting {len(products_df)} products in batches...")
            for i, chunk in enumerate(range(0, len(products_df), 10000), start=1):
                start = time.time()
                batch = products_df.iloc[chunk:chunk+10000]

                values = []
                for local_idx, row in batch.iterrows():
                    try:
                        values.append({
                            "asin": row["asin"],
                            "title": row["title"],
                            "imgUrl": row["imgUrl"],
                            "productURL": row["productURL"],
                            "stars": safe_float(row["stars"]),
                            "reviews": safe_int(row["reviews"]),
                            "price": safe_float(row["price"]),
                            "listPrice": safe_float(row["listPrice"]),
                            "category_id": safe_int(row["category_id"]),
                            "isBestSeller": bool(row["isBestSeller"]),
                            "boughtInLastMonth": safe_int(row["boughtInLastMonth"])
                        })
                    except Exception as e:
                        global_idx = chunk + local_idx
                        print(f"⚠️ Skipping row {global_idx} in batch {i} due to error: {e}")
                        print("Row content:", row.to_dict())

                try:
                    await conn.execute(
                        text("""
                            INSERT INTO products (
                                asin, title, imgUrl, productURL, stars, reviews, price, listPrice,
                                category_id, isBestSeller, boughtInLastMonth
                            ) VALUES (
                                :asin, :title, :imgUrl, :productURL, :stars, :reviews, :price, :listPrice,
                                :category_id, :isBestSeller, :boughtInLastMonth
                            )
                        """),
                        values
                    )
                    end = time.time()
                    print(f"✅ Batch {i} inserted in {end - start:.2f} seconds")
                except Exception as e:
                    print(f"❌ Batch {i} failed to insert due to error: {e}")
