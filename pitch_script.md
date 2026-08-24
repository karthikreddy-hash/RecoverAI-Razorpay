# RecoverAI — 5-Minute Pitch Script

## 0:00–0:30 — Opening

"Hi, I'm Karthik. I built RecoverAI for Razorpay's AI Revenue Recovery track.

The problem is simple: revenue doesn't disappear only because customers don't want to pay. Payments can fail because of insufficient funds, expired cards, bank issues, network failures, or repeated retries.

RecoverAI turns those failed payments into an automated, bounded recovery workflow."

## 0:30–1:15 — Problem

"Most systems stop at detecting a failed payment. RecoverAI goes one step further.

For every payment, it asks three questions:
Why is the revenue at risk?
What is the safest next intervention?
When should the agent stop and escalate?

The goal is not to retry everything. The goal is to recover the right payment with the right action."

## 1:15–2:00 — Product

"This dashboard takes a batch of failed payments.

The agent scores risk, diagnoses the failure reason, selects an action such as smart retry, reminder, payment-method update, or escalation, and records the decision.

It also has stopping rules. If a payment is recovered, we stop. If the maximum number of attempts is reached, we stop and escalate."

## 2:00–3:30 — Live Demo

"Here is a synthetic batch of failed payments.

I click Run Recovery Agent.

The dashboard now shows the number of payments analysed, total revenue at risk, simulated revenue recovered, and recovery rate.

Let's look at one example. This payment failed because of an expired card. The agent chooses Update Payment Method rather than repeatedly retrying the same method.

For an insufficient-funds case, it chooses a reminder.

For a network timeout, it chooses a smart retry.

And for a payment that has already reached the attempt limit, it escalates instead of continuing."

## 3:30–4:15 — Safety + Audit

"Every decision is logged.

The audit trail records the payment, action, amount, status and details.

This is important because a financial agent should not be a black box.

The workflow is bounded: it cannot retry forever, and it stops after successful recovery or after the configured attempt limit.

This prototype uses synthetic data and simulated outcomes, so it never moves real money."

## 4:15–4:45 — Architecture

"Technically, the system has four layers.

First, the payment-data layer.
Second, the risk and diagnosis engine.
Third, the recovery policy agent.
And fourth, the outcome and audit layer.

An optional LLM generates customer-friendly recovery messages, while the action policy remains bounded by deterministic safety rules."

## 4:45–5:00 — Closing

"RecoverAI is designed around the complete revenue-recovery loop: detect, diagnose, decide, recover, stop and audit.

The next step would be connecting the workflow to permitted Razorpay test-mode events and measuring recovery over a larger historical batch.

Thank you."
