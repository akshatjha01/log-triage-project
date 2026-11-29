"""Normalize -> store (SQLite) -> correlate -> score. Run: python pipeline.py"""
import re, sqlite3, pandas as pd
import ingest, quality

DB = "triage.db"
LABELS = {"failed": "LOGIN_FAIL", "login_error": "LOGIN_FAIL", "success": "LOGIN_SUCCESS", "login_ok": "LOGIN_SUCCESS",
          "deny": "FW_BLOCK", "allow": "FW_ALLOW", "privilege_change": "PRIV_CHANGE", "data_export": "DATA_EXPORT",
          "page_view": "APP_ACTIVITY"}
IP_TO_HOST = {"10.0.1.11": "web01", "10.0.1.21": "db01", "10.0.1.31": "vpn01"}

def norm_host(h):
    h = str(h).strip().lower().split(".corp.local")[0].replace("fw-", "")
    return IP_TO_HOST.get(h, re.sub(r"[_\-]", "", h))

def load():
    a = ingest.merge_csvs("data/auth_*.csv", ["timestamp", "host", "user", "result", "src_ip"])
    a = pd.DataFrame({"ts": pd.to_datetime(a.timestamp, format="%d/%m/%Y %H:%M:%S", utc=True), "source": "auth", "host": a.host,
                      "user": a.user, "src_ip": a.src_ip, "label": a.result})
    f = ingest.merge_csvs("data/firewall_*.csv", ["epoch", "device", "src", "action", "dport"])
    f = pd.DataFrame({"ts": pd.to_datetime(f.epoch, unit="s", utc=True), "source": "firewall", "host": f.device,
                      "user": None, "src_ip": f.src, "label": f.action, "detail": "port " + f.dport.astype(str)})
    p = pd.read_json("data/app.jsonl", lines=True)
    p = pd.DataFrame({"ts": pd.to_datetime(p.time, utc=True), "source": "app", "host": p.hostname,
                      "user": p.user, "src_ip": p.client_ip, "label": p.event})
    return pd.concat([a, f, p], ignore_index=True)

def normalize(df):
    raw = len(df)
    df["host"] = df.host.map(norm_host)
    df["event"] = df.label.str.lower().map(LABELS)
    df = df.dropna(subset=["ts", "event", "src_ip"]).drop_duplicates(["ts", "source", "host", "user", "src_ip", "event"])
    df = df.sort_values("ts").reset_index(drop=True)
    df.insert(0, "event_id", df.index + 1)
    print(f"normalized {raw} -> {len(df)} events")
    return df

def correlate(ev, window_min=10, fail_threshold=5):
    """Cluster failed logins per (src_ip, host) with gap <= window; attach related events as evidence."""
    w, leads, evid = pd.Timedelta(minutes=window_min), [], []
    fails = ev[ev.event == "LOGIN_FAIL"]
    for (ip, host), g in fails.groupby(["src_ip", "host"]):
        g = g.sort_values("ts")
        for _, c in g.groupby((g.ts.diff() > w).cumsum()):
            if len(c) < fail_threshold: continue
            s, e = c.ts.min(), c.ts.max()
            near = ev[(ev.src_ip == ip) & (ev.host == host) & (ev.ts >= s - w) & (ev.ts <= e + w)]
            succ = near[(near.event == "LOGIN_SUCCESS") & (near.ts >= s)]
            users = c.user.nunique()
            hit_user = succ.user.iloc[0] if len(succ) else None
            post = ev[(ev.user == hit_user) & (ev.src_ip == ip) & (ev.ts > succ.ts.min()) & (ev.ts <= succ.ts.min() + w) &
                      ev.event.isin(["PRIV_CHANGE", "DATA_EXPORT"])] if len(succ) else ev.iloc[0:0]
            blocks = (near.event == "FW_BLOCK").sum()
            score = len(c) + 3 * users + blocks + (25 if len(succ) else 0) + (30 if len(post) else 0)
            why = [f"{len(c)} failed logins", f"{users} user(s) targeted", f"{blocks} firewall blocks"]
            if len(succ): why.append(f"successful login as {hit_user} after failures")
            if len(post): why.append("followed by " + "/".join(sorted(post.event.unique())))
            lid = len(leads) + 1
            leads.append(dict(lead_id=lid, src_ip=ip, host=host, first_seen=s, last_seen=e, failures=len(c), users_targeted=users,
                              fw_blocks=int(blocks), compromised=bool(len(succ)), score=int(score),
                              priority="Critical" if score >= 60 else "High" if score >= 30 else "Medium",
                              summary="; ".join(why), status="New"))
            evid += [(lid, int(i)) for i in pd.concat([near, post]).event_id.unique()]
    L = pd.DataFrame(leads).sort_values("score", ascending=False) if leads else pd.DataFrame()
    return L, pd.DataFrame(evid, columns=["lead_id", "event_id"])

def run(window_min=10, fail_threshold=5, rebuild_events=True):
    con = sqlite3.connect(DB)
    if rebuild_events:
        raw = load(); quality.report(raw); ev = normalize(raw); ev.to_csv('output/events_clean.csv', index=False); ev.to_sql("events", con, if_exists="replace", index=False)
    else:
        ev = pd.read_sql("select * from events", con, parse_dates=["ts"])
    L, E = correlate(ev, window_min, fail_threshold)
    L.to_sql("leads", con, if_exists="replace", index=False); E.to_sql("lead_evidence", con, if_exists="replace", index=False)
    con.close(); return L

if __name__ == "__main__":
    L = run(); print(L[["lead_id", "src_ip", "host", "failures", "score", "priority"]].to_string(index=False))
