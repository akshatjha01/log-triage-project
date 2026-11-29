"""EXP 3 - API integration: enrich leads with IP intelligence (public API, saved mock fallback), merge, line chart."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd, requests

MOCK = {"203.0.113.45": ("Russia", "AS-BULLET", "malicious"), "198.51.100.77": ("China", "AS-HOSTCO", "suspicious"),
        "192.0.2.99": ("Brazil", "AS-CLOUDX", "suspicious")}

def lookup(ip):
    try:
        r = requests.get(f"http://ip-api.com/json/{ip}?fields=status,country,as", timeout=3).json()
        if r.get("status") == "success": return r["country"], r["as"], "unknown"
    except Exception: pass
    return MOCK.get(ip, ("Internal/Unknown", "-", "clean"))

def enrich(leads, ev):
    api = pd.DataFrame([(ip, *lookup(ip)) for ip in leads.src_ip.unique()], columns=["src_ip", "country", "asn", "reputation"])
    out = leads.merge(api, on="src_ip", how="left"); out.to_csv("output/leads_enriched.csv", index=False)
    top = ev[(ev.event == "LOGIN_FAIL") & ev.src_ip.isin(leads.src_ip.head(3))]
    ax = top.pivot_table(index=top.ts.dt.floor("15min"), columns="src_ip", values="event_id", aggfunc="count").fillna(0).plot(figsize=(8, 3.5), title="Failed logins per 15 min (top leads)")
    ax.figure.tight_layout(); ax.figure.savefig("output/lead_trend.png"); plt.close(ax.figure)
    return out
