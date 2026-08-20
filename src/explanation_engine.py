"""
PRISM Explainability Engine
"""


def generate_explanation(
    risk_result,
    behavior_result,
    intervention_result
):

    lines = []

    risk_score = risk_result.get(
        "total_score",
        0
    )

    ml_score = risk_result.get(
        "ml_risk_score",
        0
    )

    fraud_probability = risk_result.get(
        "fraud_probability",
        0
    )

    risk_level = risk_result.get(
        "risk_level",
        "UNKNOWN"
    )

    behavioral_risk = risk_result.get(
        "behavioral_risk_score",
        0
    )

    decision_risk = intervention_result.get(
        "decision_risk",
        risk_score
    )

    decision = intervention_result.get(
        "decision",
        "UNKNOWN"
    )

    lines.append(
        f"### Overall Risk: **{risk_level}**"
    )

    lines.append(
        f"- PRISM Risk Score: **{risk_score:.1f}/100**"
    )

    lines.append(
        f"- ML Fraud Risk: **{ml_score:.1f}/100**"
    )

    lines.append(
        f"- ML Fraud Probability: "
        f"**{fraud_probability * 100:.2f}%**"
    )

    lines.append("")

    lines.append(
        "### Risk Intelligence"
    )

    lines.append(
        f"- Behavioral Risk: **{behavioral_risk:.1f}/100**"
    )

    lines.append(
        f"- Decision Risk: **{decision_risk:.1f}/100**"
    )

    lines.append("")

    lines.append(
        "### Risk Factors"
    )

    components = risk_result.get(
        "components",
        {}
    )

    for key, value in components.items():

        if value > 0:

            lines.append(
                f"- {key}: **+{value:.1f} pts**"
            )

    if not any(
        value > 0
        for value in components.values()
    ):

        lines.append(
            "- No significant risk factors detected."
        )

    lines.append("")

    lines.append(
        "### Behavioral Assessment"
    )

    lines.append(
        f"- Amount deviation: "
        f"**{behavior_result.get('deviation_pct', 0):.1f}%**"
    )

    lines.append(
        f"- Statistical Z-score: "
        f"**{behavior_result.get('z_score', 0):.2f}**"
    )

    if behavior_result.get(
        "is_anomalous",
        False
    ):

        lines.append(
            "- Behavioral analysis detected "
            "**anomalous activity**."
        )

    else:

        lines.append(
            "- Behavioral analysis indicates "
            "**normal transaction behavior**."
        )

    flags = behavior_result.get(
        "behavior_flags",
        []
    )

    if flags:

        lines.append("")

        lines.append(
            "### Behavioral Risk Signals"
        )

        for flag in flags:

            lines.append(
                f"- {flag}"
            )

    lines.append("")

    lines.append(
        "### Intervention Decision"
    )

    lines.append(
        f"- Recommended intervention: "
        f"**{decision}**"
    )

    lines.append(
        f"- Rationale: "
        f"{intervention_result.get('action', '')}"
    )

    simulations = intervention_result.get(
        "simulations",
        {}
    )

    if simulations:

        best_action = min(
            simulations,
            key=lambda action:
            simulations[action][
                "total_cost"
            ]
        )

        best_cost = simulations[
            best_action
        ][
            "total_cost"
        ]

        lines.append("")

        lines.append(
            "### Decision Optimization"
        )

        lines.append(
            f"- PRISM evaluated **{len(simulations)} intervention strategies**."
        )

        lines.append(
            f"- Lowest expected business cost: "
            f"**{best_action}**"
        )

        lines.append(
            f"- Estimated expected cost: "
            f"**₹{best_cost:,.2f}**"
        )

    return "\n".join(
        lines
    )