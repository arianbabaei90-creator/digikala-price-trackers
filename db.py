from sqlalchemy import create_engine
import os
DB_URL=os.getenv("DATABASE_URL",
                   "postgresql+psycopg2://postgres:a89s65b61@localhost:5432/fastapi")
engine=create_engine(DB_URL)