"""EXP 11 - SQL insight extraction (JOIN / GROUP BY) + matplotlib dashboard (fallback for Power BI / Tableau)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from sqlalchemy import create_engine
import config
eng = create_engine(config.DB_URL)
Q = {"avg_score": "SELECT host, ROUND(AVG(score), 2) AS avg_score FROM leads GROUP BY host ORDER BY avg_score DESC",
     "by_priority": "SELECT priority, COUNT(*) AS leads FROM leads GROUP BY priority ORDER BY leads DESC",
     "workload": """SELECT a.name, COUNT(s.lead_id) AS leads FROM analysts a LEFT JOIN assignments s ON a.analyst_id = s.analyst_id
                    GROUP BY a.name ORDER BY leads DESC""",
     "top3": "SELECT src_ip, host, score FROM leads ORDER BY score DESC LIMIT 3"}
R = {k: pd.read_sql(q, eng) for k, q in Q.items()}
for k, d in R.items(): print(k, "\n", d, "\n")
fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
for a, (k, x, y, c) in zip(ax, [("avg_score", "host", "avg_score", "#2F5496"), ("by_priority", "priority", "leads", "#2E8B8B"), ("workload", "name", "leads", "#B45F06")]):
    a.bar(R[k][x], R[k][y], color=c); a.set_title(k.replace("_", " ").title())
fig.suptitle("SOC Triage Dashboard"); fig.tight_layout(); fig.savefig("output/bi_dashboard.png")
