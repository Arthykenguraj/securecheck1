# scripts/db_utils.py
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()  # loads .env

DATABASE_URI = os.getenv("DATABASE_URI", "sqlite:///securecheck.db")
engine = create_engine(DATABASE_URI, future=True)
