"""EXP 4 + 7 - Automated ETL with logging; loads the final tables into PostgreSQL (DB_URL) via SQLAlchemy."""
import logging, sqlite3, pandas as pd, pipeline, quality, config
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler("output/etl.log")])
log = logging.getLogger("etl")

def extract():
    raw = pipeline.load(); log.info("EXTRACT: %d raw rows from auth, firewall, app", len(raw)); return raw

def transform(raw):
    log.info("TRANSFORM: quality %s", quality.report(raw)); ev = pipeline.normalize(raw)
    log.info("TRANSFORM: %d clean events", len(ev)); return ev

def load(ev):
    with sqlite3.connect(pipeline.DB) as con: ev.to_sql("events", con, if_exists="replace", index=False)
    L = pipeline.run(rebuild_events=False); log.info("LOAD: %d leads in local store", len(L))
    try:
        from sqlalchemy import create_engine
        eng = create_engine(config.DB_URL)
        with sqlite3.connect(pipeline.DB) as con:
            for t in ["events", "leads", "lead_evidence"]:
                d = pd.read_sql(f"select * from {t}", con); d.to_sql(t, eng, if_exists="replace", index=False)
                log.info("LOAD: %s -> %s (%d rows)", t, config.DB_URL.split('@')[-1], len(d))
    except Exception as e: log.error("SQLAlchemy load skipped: %s", e)
    return L

def run_pipeline(): return load(transform(extract()))
if __name__ == "__main__": run_pipeline()
