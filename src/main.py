from fastapi import FastAPI, Query
from contextlib import asynccontextmanager
from src.db import database
from src.init_db import create_database_if_not_exists
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim
import numpy as np

model = SentenceTransformer('distiluse-base-multilingual-cased-v1')

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_database_if_not_exists()
    await database.connect()
    yield
    await database.disconnect()

app = FastAPI(lifespan=lifespan)

@app.get("/health")
async def read_root():
    return {"message": "Hello!"}

async def get_categories():
    query = "SELECT id, category_name FROM categories"
    rows = await database.fetch_all(query=query)
    return [{"id": row["id"], "name": row["category_name"]} for row in rows]

async def get_top_products(category_id: int, keyword: str):
    query = """
        SELECT asin, title, imgUrl, productURL, stars, reviews, price, listPrice, isBestSeller, boughtInLastMonth
        FROM products
        WHERE category_id = :category_id
            AND (LOWER(title) LIKE LOWER(:kw))
        ORDER BY boughtInLastMonth DESC
        LIMIT 10
    """
    return await database.fetch_all(
        query=query,
        values={
            "category_id": category_id,
            "kw": f"%{keyword}%"
        }
    )

@app.get("/predict")
async def predict_category(query: str = Query(...)):
    categories = await get_categories()
    category_names = [c["name"] for c in categories]
    category_embeddings = model.encode(category_names, convert_to_tensor=True)
    query_embedding = model.encode(query, convert_to_tensor=True)
    similarities = cos_sim(query_embedding, category_embeddings)[0]
    top_indices = similarities.cpu().numpy().argsort()[::-1][:3]
    top_matches = []
    for i in top_indices:
        cat = categories[i]
        confidence = similarities[i].cpu().item()
        products = await get_top_products(cat["id"], query)
        top_matches.append({
            "category": cat["name"],
            "confidence": round(confidence, 4),
            "products": [dict(p) for p in products]
        })
    return {
        "query": query,
        "top_matches": top_matches
    }
