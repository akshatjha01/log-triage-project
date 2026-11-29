"""Creates mock logs from 3 systems, each with its own timestamp / host / label style."""
import json, random, csv
from datetime import datetime, timedelta, timezone
random.seed(7)
START = datetime(2026, 11, 10, 6, 0, 0)
USERS = ["asha", "rohan", "meera", "vikram", "neha", "admin", "svc_backup"]
HOSTS = {"web01": "10.0.1.11", "db01": "10.0.1.21", "vpn01": "10.0.1.31"}
auth, fw, app = [], [], []

def t(minutes): return START + timedelta(minutes=minutes, seconds=random.randint(0, 59))
def add_auth(ts, h, u, ok, ip): auth.append([ts.strftime("%d/%m/%Y %H:%M:%S"), h.upper(), u, "SUCCESS" if ok else "FAILED", ip])
def add_fw(ts, h, ip, act, port): fw.append([int(ts.replace(tzinfo=timezone.utc).timestamp()), HOSTS[h] if random.random() < .5 else f"fw-{h}.corp.local", ip, act, port])
def add_app(ts, h, u, ev, ip):
    app.append({"time": ts.replace(tzinfo=timezone(timedelta(0))).isoformat(), "hostname": h[:-2].title() + "_" + h[-2:], "user": u, "event": ev, "client_ip": ip})

# background noise
for _ in range(400):
    m, h, u = random.randint(0, 720), random.choice(list(HOSTS)), random.choice(USERS)
    ip = f"192.168.{random.randint(1,3)}.{random.randint(10,60)}"
    add_auth(t(m), h, u, random.random() > .08, ip)
    if random.random() < .5: add_fw(t(m), h, ip, random.choice(["ALLOW"] * 9 + ["DENY"]), random.choice([22, 80, 443]))
    if random.random() < .3: add_app(t(m), h, u, random.choice(["login_ok", "page_view", "login_error"]), ip)

# Scenario 1: brute force on admin, success, then data export (critical)
ip = "203.0.113.45"; base = 200
for i in range(25):
    add_auth(t(base + i * .3), "web01", "admin", False, ip); add_fw(t(base + i * .3), "web01", ip, "DENY", 22)
add_auth(t(base + 9), "web01", "admin", True, ip)
add_app(t(base + 11), "web01", "admin", "privilege_change", ip); add_app(t(base + 13), "web01", "admin", "data_export", ip)
# Scenario 2: password spray across many users (high)
ip = "198.51.100.77"
for i, u in enumerate(USERS * 3):
    add_auth(t(400 + i), "vpn01", u, False, ip); add_fw(t(400 + i), "vpn01", ip, "DENY", 443)
# Scenario 3: port scan + few failures (medium)
ip = "192.0.2.99"
for p in range(20, 45): add_fw(t(550), "db01", ip, "DENY", p)
for i in range(6): add_auth(t(552 + i), "db01", "svc_backup", False, ip)

def write(name, header, rows):
    with open(f"data/{name}", "w", newline="") as f: csv.writer(f).writerows([header] + rows)
auth += [auth[5], auth[9], ["", "WEB01", "asha", "FAILED", "192.168.1.5"]]  # duplicates + missing timestamp
auth.append([auth[3][0], "DB01", "", "FAILED", "192.168.2.7"])               # missing user
for name, header, rows in [("auth", ["timestamp", "host", "user", "result", "src_ip"], sorted(auth)),
                           ("firewall", ["epoch", "device", "src", "action", "dport"], sorted(fw))]:
    h = len(rows) // 2                                                      # data arrives as multiple CSV files
    write(f"{name}_1.csv", header, rows[:h]); write(f"{name}_2.csv", header, rows[h:])
with open("data/app.jsonl", "w") as f:
    for r in sorted(app, key=lambda r: r["time"]): f.write(json.dumps(r) + "\n")
print(len(auth), len(fw), len(app), "records written")
