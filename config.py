import os
DB_URL = os.getenv("DB_URL", "sqlite:///triage.db")   # PostgreSQL: postgresql+psycopg2://postgres:admin@localhost:5432/de_lab
PG = dict(host="localhost", port=5432, dbname="de_lab", user="postgres", password=os.getenv("PGPASSWORD", "admin"))
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
