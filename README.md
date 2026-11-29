# Cybersecurity Log Correlation & Incident Triage - Data Engineering & Visualization Lab project
Setup: `pip install -r requirements.txt`. Run everything: `python run_all.py`. Dashboard: `streamlit run app.py`.
Default store is SQLite (works anywhere). For PostgreSQL set `DB_URL=postgresql+psycopg2://postgres:admin@localhost:5432/de_lab`
(create DB `de_lab` first); MongoDB needs `mongod` running; PySpark needs Java.

| Exp | Topic | Where it is used in the project |
|---|---|---|
| 1 | CSV ingestion (read, validate, merge) | `ingest.py` merges split auth/firewall CSV files |
| 2 | Data quality + Matplotlib | `quality.py` -> missing, duplicates, IQR outliers, `output/data_quality.png` |
| 3 | API integration + trend chart | `enrich.py` IP-intelligence API (mock fallback) merged with leads, `lead_trend.png` |
| 4 | ETL with logging | `etl.py` extract / transform / load, `output/etl.log` |
| 5 | PostgreSQL load (psycopg2) | `pg_load.py` loads cleaned events into `transformed_data` |
| 6 | Python + PostgreSQL CRUD | `team_crud.py` teams, roles, analysts, lead assignments |
| 7 | CSV -> SQLAlchemy -> PostgreSQL pipeline | `etl.py` `load()` writes events/leads tables to `DB_URL` |
| 8 | pymongo operations | `mongo_cases.py` `exp8()` on the alerts collection |
| 9 | MongoDB application (CRUD) | `mongo_cases.py` `exp9()` incident cases with embedded evidence and notes |
| 10 | PySpark cleaning + features | `spark_features.py` per-IP features and risk flag |
| 11 | SQL insights + BI | `sql_insights.py` queries + `bi_dashboard.png`; connect Power BI/Tableau to the same PostgreSQL tables |
| 12 | Cloud pipeline tools study | `docs/cloud_study.md` |
Core: `pipeline.py` (normalize, correlate, score) and `app.py` (triage dashboard, evidence view, search, review queue).
