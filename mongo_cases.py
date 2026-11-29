"""EXP 8 - pymongo collection practice (insert/search/update/replace/remove/aggregate) on raw alerts.
EXP 9 - Incident case management (hospital-style CRUD): Teams, Analysts, Cases (+ embedded evidence & notes)."""
import pandas as pd
from pymongo import MongoClient
import config
db = MongoClient(config.MONGO_URI)["soc_db"]

def exp8():
    a = db.alerts; a.drop()
    a.insert_one({"src_ip": "10.9.9.9", "failures": 3, "host": "web01"})
    a.insert_many(pd.read_csv("output/leads_enriched.csv")[["src_ip", "host", "failures", "score", "priority"]].to_dict("records"))
    print(a.find_one({"src_ip": "203.0.113.45"})); print(list(a.find({"score": {"$gt": 50}}, {"_id": 0})))
    a.update_one({"src_ip": "10.9.9.9"}, {"$set": {"priority": "Low"}, "$inc": {"failures": 1}})
    a.replace_one({"src_ip": "10.9.9.9"}, {"src_ip": "10.9.9.9", "note": "replaced document"})
    a.delete_many({"note": {"$exists": True}})
    print(list(a.aggregate([{"$group": {"_id": "$host", "leads": {"$sum": 1}, "avg_score": {"$avg": "$score"}}}, {"$sort": {"avg_score": -1}}])))

def exp9():
    db.teams.drop(); db.analysts.drop(); db.cases.drop()
    db.teams.insert_many([{"_id": 1, "name": "Tier-1 SOC"}, {"_id": 2, "name": "Incident Response"}])
    db.analysts.insert_many([{"_id": 1, "name": "Asha", "team_id": 1}, {"_id": 2, "name": "Meera", "team_id": 2}])
    ev = pd.read_csv("output/events_clean.csv")
    for r in pd.read_csv("output/leads_enriched.csv").itertuples():          # CREATE a case per lead, evidence embedded
        e = ev[(ev.src_ip == r.src_ip) & (ev.host == r.host)].head(10)[["event_id", "ts", "event", "user"]].astype(str)
        db.cases.insert_one({"lead_id": int(r.lead_id), "src_ip": r.src_ip, "priority": r.priority, "status": "Open",
                             "analyst_id": 1 if r.priority != "Critical" else 2, "evidence": e.to_dict("records"), "notes": []})
    db.cases.update_one({"priority": "Critical"}, {"$push": {"notes": "Reset password, block IP at firewall"}, "$set": {"status": "Escalated"}})  # UPDATE
    print(list(db.cases.find({"status": "Escalated"}, {"_id": 0, "evidence": 0})))                                                           # READ
    db.cases.delete_many({"priority": "Medium"})                                                                                             # DELETE
    print(list(db.cases.aggregate([{"$lookup": {"from": "analysts", "localField": "analyst_id", "foreignField": "_id", "as": "a"}},
                                   {"$group": {"_id": {"$first": "$a.name"}, "cases": {"$sum": 1}}}])))
if __name__ == "__main__": exp8(); exp9()
