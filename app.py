"""Dashboard. Run: streamlit run app.py"""
import sqlite3, pandas as pd, streamlit as st
import pipeline

st.set_page_config("Log Triage", layout="wide")
st.title("Cybersecurity Log Correlation & Incident Triage")
win = st.sidebar.slider("Correlation window (minutes)", 1, 60, 10)
thr = st.sidebar.slider("Min. failed logins per lead", 2, 20, 5)
if st.sidebar.button("Re-run correlation") or "L" not in st.session_state:
    st.session_state.L = pipeline.run(win, thr, rebuild_events="L" not in st.session_state)

con = sqlite3.connect(pipeline.DB)
ev = pd.read_sql("select * from events", con, parse_dates=["ts"])
L = pd.read_sql("select * from leads order by score desc", con)
E = pd.read_sql("select * from lead_evidence", con)

c = st.columns(4)
c[0].metric("Normalized events", len(ev))
c[1].metric("Failed-login rate", f"{(ev.event == 'LOGIN_FAIL').sum() / ev.event.isin(['LOGIN_FAIL', 'LOGIN_SUCCESS']).sum():.1%}")
c[2].metric("Leads raised", len(L))
c[3].metric("Possible compromises", int(L.compromised.sum()) if len(L) else 0)

a, b = st.columns(2)
a.subheader("Failed logins per hour")
a.line_chart(ev[ev.event == "LOGIN_FAIL"].set_index("ts").resample("1h").size())
b.subheader("Top source IPs by failed logins")
b.bar_chart(ev[ev.event == "LOGIN_FAIL"].src_ip.value_counts().head(8))

st.subheader("Analyst review queue")
if L.empty:
    st.info("No leads at these settings.")
else:
    st.dataframe(L[["lead_id", "priority", "score", "src_ip", "host", "failures", "users_targeted", "fw_blocks", "status", "summary"]],
                 hide_index=True, use_container_width=True)
    pick = st.selectbox("Inspect lead", L.lead_id, format_func=lambda i: f"#{i} - {L.set_index('lead_id').loc[i, 'src_ip']}")
    new = st.selectbox("Set status", ["New", "Investigating", "Escalated", "False positive", "Closed"])
    if st.button("Save status"):
        con.execute("update leads set status=? where lead_id=?", (new, int(pick))); con.commit(); st.rerun()
    st.write("**Evidence (supporting records):**")
    st.dataframe(ev[ev.event_id.isin(E[E.lead_id == pick].event_id)], hide_index=True, use_container_width=True)

st.subheader("Search normalized events")
q = st.text_input("Search (IP, user, host, event)")
view = ev[ev.astype(str).apply(lambda r: r.str.contains(q, case=False).any(), axis=1)] if q else ev
st.dataframe(view.head(500), hide_index=True, use_container_width=True)
