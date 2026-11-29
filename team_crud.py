"""EXP 6 - SOC team management (Teams, Roles, Analysts) with CRUD on PostgreSQL via SQLAlchemy; leads get assigned to analysts."""
import pandas as pd
from sqlalchemy import MetaData, Table, Column, Integer, String, ForeignKey, create_engine, select, insert, update, delete
import config
eng, md = create_engine(config.DB_URL), MetaData()
teams = Table("teams", md, Column("team_id", Integer, primary_key=True), Column("team_name", String(50), nullable=False))
roles = Table("roles", md, Column("role_id", Integer, primary_key=True), Column("role_name", String(50), nullable=False))
analysts = Table("analysts", md, Column("analyst_id", Integer, primary_key=True), Column("name", String(80)),
                 Column("team_id", ForeignKey("teams.team_id")), Column("role_id", ForeignKey("roles.role_id")))
assignments = Table("assignments", md, Column("lead_id", Integer, primary_key=True), Column("analyst_id", ForeignKey("analysts.analyst_id")))

def create_analyst(name, team_id, role_id):
    with eng.begin() as c: c.execute(insert(analysts).values(name=name, team_id=team_id, role_id=role_id))
def read_analysts():
    with eng.connect() as c: return c.execute(select(analysts.c.analyst_id, analysts.c.name, teams.c.team_name, roles.c.role_name)
                                             .join(teams).join(roles)).fetchall()
def update_analyst(aid, **kw):
    with eng.begin() as c: c.execute(update(analysts).where(analysts.c.analyst_id == aid).values(**kw))
def delete_analyst(aid):
    with eng.begin() as c: c.execute(delete(analysts).where(analysts.c.analyst_id == aid))

def assign_leads():
    """Highest-priority leads go round-robin to analysts."""
    L = pd.read_sql("select lead_id from leads order by score desc", eng); ids = [r[0] for r in read_analysts()]
    with eng.begin() as c:
        c.execute(delete(assignments))
        for i, lid in enumerate(L.lead_id): c.execute(insert(assignments).values(lead_id=int(lid), analyst_id=ids[i % len(ids)]))

if __name__ == "__main__":
    md.drop_all(eng); md.create_all(eng)
    with eng.begin() as c:
        c.execute(insert(teams), [{"team_name": "Tier-1 SOC"}, {"team_name": "Incident Response"}])
        c.execute(insert(roles), [{"role_name": "Analyst"}, {"role_name": "Senior Analyst"}, {"role_name": "Lead"}])
    create_analyst("Asha", 1, 1); create_analyst("Rohan", 1, 2); create_analyst("Meera", 2, 3)
    update_analyst(1, role_id=2); create_analyst("Temp", 1, 1); delete_analyst(4)
    print(read_analysts()); assign_leads(); print("leads assigned")
