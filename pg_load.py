"""EXP 5 - Load the transformed CSV into PostgreSQL sink with psycopg2 execute_values."""
import pandas as pd, psycopg2, config
from psycopg2.extras import execute_values
df = pd.read_csv("output/events_clean.csv")
conn = psycopg2.connect(**config.PG); cur = conn.cursor()
cur.execute('DROP TABLE IF EXISTS transformed_data')
cur.execute("CREATE TABLE transformed_data (" + ", ".join(f'"{c}" TEXT' for c in df.columns) + ")")
execute_values(cur, "INSERT INTO transformed_data VALUES %s", [tuple(r) for r in df.astype(str).values])
conn.commit(); cur.execute("SELECT COUNT(*) FROM transformed_data")
print("rows loaded:", cur.fetchone()[0]); conn.close()
