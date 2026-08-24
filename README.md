# RecoverAI — AI Revenue Recovery Agent

## Razorpay AI Builder Internship 2026 — Track 3: AI Revenue Recovery

RecoverAI is a working prototype that closes the loop from **revenue-at-risk detection → diagnosis → bounded intervention → simulated recovery → stopping rules → audit trail**.

Razorpay's Track 3 asks builders to show measured money recovered across a batch, compliant escalation, stopping rules and an audit trail. This project is deliberately built around those requirements.

> **Safety:** This prototype uses synthetic payment data and simulated outcomes. It never moves real money or asks for card/OTP data.

## Features

- Batch analysis of failed payments
- Revenue-at-risk calculation
- Explainable risk scoring
- Agentic action selection:
  - Smart retry
  - Reminder
  - Update payment method
  - Escalation
- Bounded maximum-attempt policy
- Stop-after-recovery rule
- Optional LLM message generation
- Measured recovery amount and recovery rate
- SQLite audit trail
- CSV upload and result download
- Streamlit dashboard

## Architecture

```text
CSV / synthetic payment batch
          |
          v
   Risk + diagnosis engine
          |
          v
    Recovery policy agent
          |
   +------+------+------+
   |      |      |      |
 Retry Reminder Update Escalate
   |      |      |      |
   +------+------+------+
          |
          v
 Simulated outcome / audit
          |
          v
 Recovery metrics + dashboard
```

## Run locally

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Optional LLM

Copy `.env.example` to `.env` and set an API key, then export it in your shell. The project works without an LLM using safe local fallback messages.

## Demo flow

1. Open the dashboard.
2. Use the included synthetic batch.
3. Click **Run Recovery Agent**.
4. Show revenue at risk and recovered.
5. Explain 2–3 agent decisions.
6. Show the stopping rule.
7. Show the audit trail.
8. Upload another CSV to demonstrate generality.

## Important honesty note

The recovery amounts are **simulated benchmark results** from synthetic data. For the pitch, call them "simulated recovery results" unless you later connect the agent to a permitted test-mode payment environment and collect real test evidence.

## Future extension

- Connect to permitted Razorpay test-mode APIs
- Add historical learning from recovery outcomes
- Add merchant-configurable policies
- Add webhook/event ingestion
- Add human approval for high-value actions
