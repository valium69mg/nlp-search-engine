from dotenv import load_dotenv
from databases import Database
import os
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

database = Database(DATABASE_URL, min_size=5, max_size=20)
