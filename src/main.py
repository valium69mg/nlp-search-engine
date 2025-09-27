from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.db import database
from src.init_db import create_database_if_not_exists 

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
