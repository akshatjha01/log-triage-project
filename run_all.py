"""Runs every experiment in order. Optional services (PostgreSQL, MongoDB, Spark) are skipped with a message if unavailable."""
import subprocess, sys, generate_data  # noqa: F401  (generates data/ on import)
import etl, enrich, pandas as pd, sqlite3, pipeline
print("== EXP 1-4, 7: ingest -> quality -> ETL -> store"); L = etl.run_pipeline()
print("== EXP 3: enrichment"); ev = pd.read_sql("select * from events", sqlite3.connect(pipeline.DB), parse_dates=["ts"]); print(enrich.enrich(L, ev)[["src_ip", "country", "reputation", "score"]])
for name in ["pg_load", "team_crud", "mongo_cases", "spark_features", "sql_insights"]:   # EXP 5, 6, 8+9, 10, 11
    print(f"== {name}"); r = subprocess.run([sys.executable, f"{name}.py"], capture_output=True, text=True); print(r.stdout[-600:] or r.stderr[-300:])
