
import os
import json
import random
from dataclasses import dataclass

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

@dataclass
class RecoveryAgent:
    max_attempts: int = 2
    stop_after_recovered: bool = True

    def score_risk(self, row):
        reason = str(row["failure_reason"]).lower()
        days = int(row["days_since_failure"])
        attempts = int(row["attempts"])
        score = 0.35
        if "insufficient" in reason:
            score += 0.25
        elif "expired" in reason:
            score += 0.20
        elif "network" in reason or "timeout" in reason:
            score += 0.15
        elif "bank" in reason:
            score += 0.10
        score += min(days * 0.03, 0.15)
        score += min(attempts * 0.05, 0.15)
        return round(min(score, 0.99), 2)

    def choose_action(self, row, risk):
        reason = str(row["failure_reason"]).lower()
        attempts = int(row["attempts"])
        days = int(row["days_since_failure"])

        if attempts >= self.max_attempts:
            return "ESCALATE"

        if "expired" in reason:
            return "UPDATE_PAYMENT_METHOD"

        if "insufficient" in reason:
            return "REMINDER"

        if "network" in reason or "timeout" in reason:
            return "SMART_RETRY"

        if "bank" in reason:
            return "SMART_RETRY"

        if days >= 7:
            return "ESCALATE"

        return "SMART_RETRY"

    def generate_message(self, row, action):
        customer = row["customer_id"]
        amount = row["amount"]
        reason = row["failure_reason"]

        # Optional LLM path. The app remains fully usable without an API key.
        if OpenAI and os.getenv("OPENAI_API_KEY"):
            try:
                client = OpenAI()
                prompt = (
                    f"Write a short, polite payment recovery message for customer {customer}. "
                    f"Amount ₹{amount:.0f}. Failure reason: {reason}. "
                    f"Recovery action: {action}. Never threaten, never claim payment succeeded, "
                    f"and do not request sensitive card/OTP details."
                )
                r = client.responses.create(model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"),
                                            input=prompt)
                return r.output_text.strip()
            except Exception:
                pass

        templates = {
            "SMART_RETRY": f"Hi {customer}, your payment of ₹{amount:.0f} could not be completed. We will retry it shortly. Please ensure your payment method is available.",
            "REMINDER": f"Hi {customer}, your payment of ₹{amount:.0f} needs attention. Please check your payment method and try again when convenient.",
            "UPDATE_PAYMENT_METHOD": f"Hi {customer}, the payment method used for ₹{amount:.0f} appears to be expired. Please update your payment method to continue.",
            "ESCALATE": f"Hi {customer}, we could not complete the payment of ₹{amount:.0f} after our recovery attempts. Our support team can help you complete it."
        }
        return templates[action]

    def simulate_outcome(self, row, action):
        # Synthetic deterministic-ish demo outcome. It does NOT move real money.
        seed = sum(ord(c) for c in str(row["payment_id"])) + int(float(row["amount"]))
        rng = random.Random(seed)
        probs = {
            "SMART_RETRY": 0.62,
            "REMINDER": 0.48,
            "UPDATE_PAYMENT_METHOD": 0.58,
            "ESCALATE": 0.18
        }
        return "RECOVERED" if rng.random() < probs[action] else "NOT_RECOVERED"

    def process(self, row):
        risk = self.score_risk(row)
        action = self.choose_action(row, risk)
        status = self.simulate_outcome(row, action)
        message = self.generate_message(row, action)

        # Stopping rule: never continue once the max attempts is reached.
        stopping_reason = None
        if int(row["attempts"]) >= self.max_attempts:
            stopping_reason = "Maximum attempts reached"
        elif status == "RECOVERED" and self.stop_after_recovered:
            stopping_reason = "Payment recovered; workflow stopped"

        return {
            "payment_id": row["payment_id"],
            "customer_id": row["customer_id"],
            "amount": float(row["amount"]),
            "failure_reason": row["failure_reason"],
            "risk_score": risk,
            "action": action,
            "status": status,
            "stopping_reason": stopping_reason,
            "message": message
        }
