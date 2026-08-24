
import os, json, sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st
from agent import RecoveryAgent

st.set_page_config(page_title="RecoverAI", page_icon="💸", layout="wide")

DB = "recoverai.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS audit_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        payment_id TEXT,
        action TEXT,
        reason TEXT,
        amount REAL,
        status TEXT,
        details TEXT
    )""")
    con.commit()
    con.close()

def log_event(payment_id, action, reason, amount, status, details):
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO audit_log VALUES(NULL,?,?,?,?,?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), payment_id,
                 action, reason, amount, status, json.dumps(details)))
    con.commit()
    con.close()

def get_logs():
    con = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM audit_log ORDER BY id DESC", con)
    con.close()
    return df

init_db()
st.title("💸 RecoverAI — AI Revenue Recovery Agent")
st.caption("Detect → Diagnose → Decide → Recover → Stop → Audit")

with st.sidebar:
    st.header("Recovery Controls")
    max_attempts = st.slider("Maximum recovery attempts", 1, 3, 2)
    stop_after_recovered = st.checkbox("Stop workflow after successful recovery", True)
    llm_enabled = bool(os.getenv("OPENAI_API_KEY"))
    st.write("LLM message generation:", "Enabled" if llm_enabled else "Local fallback")
    st.info("Demo uses synthetic payment data. No real money movement occurs.")

uploaded = st.file_uploader("Upload failed-payment CSV", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded)
else:
    df = pd.read_csv("data/payments.csv")

required = {"payment_id","customer_id","amount","failure_reason","attempts","days_since_failure"}
missing = required - set(df.columns)
if missing:
    st.error(f"Missing columns: {', '.join(sorted(missing))}")
    st.stop()

agent = RecoveryAgent(max_attempts=max_attempts, stop_after_recovered=stop_after_recovered)

if st.button("🚀 Run Recovery Agent", type="primary"):
    results = []
    for _, row in df.iterrows():
        result = agent.process(row.to_dict())
        results.append(result)
        log_event(
            result["payment_id"], result["action"], result["failure_reason"],
            result["amount"], result["status"], result
        )
    out = pd.DataFrame(results)
    st.session_state["results"] = out

if "results" in st.session_state:
    out = st.session_state["results"]
    total = out["amount"].sum()
    recovered = out.loc[out["status"] == "RECOVERED", "amount"].sum()
    at_risk = out["amount"].sum()
    rate = (recovered / at_risk * 100) if at_risk else 0

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Payments analysed", len(out))
    c2.metric("Revenue at risk", f"₹{at_risk:,.0f}")
    c3.metric("Revenue recovered", f"₹{recovered:,.0f}")
    c4.metric("Recovery rate", f"{rate:.1f}%")

    st.subheader("Agent decisions")
    display_cols = ["payment_id","amount","failure_reason","risk_score","action","status","message"]
    st.dataframe(out[display_cols], use_container_width=True)

    st.subheader("Recovery by action")
    action_summary = out.groupby("action").agg(
        payments=("payment_id","count"),
        revenue=("amount","sum"),
        recovered=("status", lambda s: (s=="RECOVERED").sum())
    ).reset_index()
    st.bar_chart(action_summary.set_index("action")[["revenue"]])

    csv = out.to_csv(index=False).encode()
    st.download_button("Download run results", csv, "recoverai_results.csv", "text/csv")

st.divider()
st.subheader("Audit trail")
logs = get_logs()
if len(logs):
    st.dataframe(logs, use_container_width=True)
else:
    st.info("Run the agent to create an audit trail.")
