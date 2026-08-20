# PRISM — AI Risk Manager

PRISM is a real-time transaction risk decisioning system. It scores every
incoming transaction, analyzes it for behavioral anomalies against the
user's normal pattern, and returns one of five graduated interventions —
**ALLOW / MONITOR / VERIFY / HOLD / BLOCK** — instead of a blunt allow/block
decision. Every decision comes with a plain-language explanation of why it
was made.

## Problem it solves
Most fraud systems are binary (block or allow), which either lets risky
transactions through or blocks legitimate users too aggressively. PRISM
introduces graduated response so low/medium risk activity is monitored or
challenged (step-up verification) instead of being outright blocked,
improving both security and user experience.

## Architecture
```
User Transaction Input
        ↓
Risk Engine            (src/risk_engine.py)
        ↓
Behavioral Deviation Analysis   (src/behavior_engine.py)
        ↓
PRISM Intervention Simulator    (src/intervention_engine.py)
        ↓
ALLOW / MONITOR / VERIFY / HOLD / BLOCK
        ↓
AI-style Decision Explanation   (src/explanation_engine.py)
        ↓
Professional Dashboard          (app.py — Streamlit)
```

## How it works
1. **Risk Engine** scores the transaction (0-100) based on amount deviation
   from the user's historical average, odd-hour activity, transaction
   velocity, and new device/location signals.
2. **Behavior Engine** flags specific anomalies in plain language (e.g.
   "Transaction amount is 3x+ the user's typical spend").
3. **Intervention Engine** maps the score to a graduated decision.
4. **Explanation Engine** turns the score breakdown and flags into a
   human-readable rationale for the decision.
5. **Dashboard** (Streamlit) lets you simulate a user profile and an
   incoming transaction, then visualizes the decision, score breakdown,
   and explanation live.

## Setup
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```

## Build challenges & technical obstacles
- **Cold-start problem**: a brand-new user has no transaction history to
  compare against. PRISM handles this by falling back to a default
  std-deviation estimate (25% of average) so the score doesn't break on
  day-one users.
- **Avoiding false positives on legitimate large purchases**: a naive
  z-score alone over-flags occasional big-ticket purchases. PRISM caps the
  amount-deviation contribution at 60/100 so no single factor can trigger
  a BLOCK on its own — it always needs corroborating signals (odd hour,
  new device, velocity) to escalate past VERIFY.
- **Explainability**: risk scores alone are not audit-friendly. The
  Explanation Engine was built as a separate module specifically so every
  decision has a traceable, human-readable reason, which matters for
  compliance and for user trust when a transaction is challenged.

## Future work
- Replace rule-based scoring with a trained model (models/ directory is
  scaffolded for this) using scikit-learn, trained on historical
  transaction data.
- Persist user profiles in data/ instead of manual sidebar input.
