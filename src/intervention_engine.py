"""
PRISM Intervention Optimization Engine
"""

INTERVENTIONS = [
    "ALLOW",
    "MONITOR",
    "VERIFY",
    "HOLD",
    "BLOCK"
]


ACTION_DESCRIPTIONS = {

    "ALLOW":
        "Transaction proceeds normally.",

    "MONITOR":
        "Transaction proceeds with enhanced monitoring.",

    "VERIFY":
        "Request step-up verification such as OTP or additional authentication.",

    "HOLD":
        "Temporarily hold the transaction for automated or manual review.",

    "BLOCK":
        "Block the transaction and flag it for investigation."
}


def calculate_trust_score(
    transaction,
    behavior_result=None
):

    trust = 100.0

    if transaction.get(
        "is_new_device",
        False
    ):
        trust -= 20

    if transaction.get(
        "is_new_location",
        False
    ):
        trust -= 20

    velocity = int(
        transaction.get(
            "txns_last_hour",
            1
        )
    )

    if velocity >= 8:
        trust -= 25

    elif velocity > 3:
        trust -= 15

    if behavior_result:

        flags = behavior_result.get(
            "behavior_flags",
            []
        )

        trust -= min(
            len(flags) * 5,
            25
        )

    return round(
        max(
            0.0,
            min(
                trust,
                100.0
            )
        ),
        1
    )


def calculate_decision_risk(
    risk_score,
    behavior_result=None
):

    behavior_risk = 0.0

    if behavior_result:

        behavior_risk = float(
            behavior_result.get(
                "behavior_risk_score",
                0
            )
        )

    return round(
        min(
            100.0,
            (
                float(risk_score) * 0.55
                +
                behavior_risk * 0.45
            )
        ),
        1
    )


def simulate_interventions(
    risk_score,
    transaction,
    behavior_result=None
):

    amount = float(
        transaction.get(
            "amount",
            1000
        )
    )

    decision_risk = calculate_decision_risk(
        risk_score,
        behavior_result
    )

    risk_probability = (
        decision_risk / 100
    )

    genuine_probability = (
        1
        - risk_probability
    )

    trust_score = calculate_trust_score(
        transaction,
        behavior_result
    )

    parameters = {

        "ALLOW": {
            "fraud_reduction": 0.00,
            "friction_rate": 0.000,
            "operational_cost": 0,
            "rejection_rate": 0.00
        },

        "MONITOR": {
            "fraud_reduction": 0.30,
            "friction_rate": 0.002,
            "operational_cost": 10,
            "rejection_rate": 0.01
        },

        "VERIFY": {
            "fraud_reduction": 0.78,
            "friction_rate": 0.015,
            "operational_cost": 25,
            "rejection_rate": 0.03
        },

        "HOLD": {
            "fraud_reduction": 0.92,
            "friction_rate": 0.025,
            "operational_cost": 45,
            "rejection_rate": 0.05
        },

        "BLOCK": {
            "fraud_reduction": 1.00,
            "friction_rate": 0.05,
            "operational_cost": 15,
            "rejection_rate": 0.12
        }
    }

    simulations = {}

    for action, params in parameters.items():

        remaining_fraud = (
            risk_probability
            *
            (
                1
                -
                params[
                    "fraud_reduction"
                ]
            )
        )

        fraud_loss = (
            amount
            * remaining_fraud
        )

        friction_cost = (
            amount
            * params[
                "friction_rate"
            ]
        )

        revenue_loss = (
            amount
            * genuine_probability
            *
            params[
                "rejection_rate"
            ]
        )

        trust_penalty = (
            1
            +
            (
                100
                - trust_score
            )
            / 100
            * 0.15
        )

        if action in [
            "HOLD",
            "BLOCK"
        ]:

            revenue_loss *= trust_penalty

        operational_cost = params[
            "operational_cost"
        ]

        total_cost = (
            fraud_loss
            +
            friction_cost
            +
            revenue_loss
            +
            operational_cost
        )

        simulations[action] = {

            "fraud_loss":
                round(
                    fraud_loss,
                    2
                ),

            "friction_cost":
                round(
                    friction_cost,
                    2
                ),

            "revenue_loss":
                round(
                    revenue_loss,
                    2
                ),

            "operational_cost":
                round(
                    operational_cost,
                    2
                ),

            "total_cost":
                round(
                    total_cost,
                    2
                )
        }

    return (
        simulations,
        trust_score,
        decision_risk
    )


def decide_intervention(
    risk_score,
    transaction=None,
    behavior_result=None
):

    if transaction is None:

        if risk_score < 20:
            decision = "ALLOW"

        elif risk_score < 40:
            decision = "MONITOR"

        elif risk_score < 60:
            decision = "VERIFY"

        elif risk_score < 80:
            decision = "HOLD"

        else:
            decision = "BLOCK"

        return {

            "decision":
                decision,

            "action":
                ACTION_DESCRIPTIONS[
                    decision
                ],

            "risk_score":
                round(
                    risk_score,
                    1
                ),

            "simulations":
                {},

            "trust_score":
                None,

            "decision_risk":
                round(
                    risk_score,
                    1
                )
        }

    (
        simulations,
        trust_score,
        decision_risk
    ) = simulate_interventions(
        risk_score,
        transaction,
        behavior_result
    )

    decision = min(
        simulations,
        key=lambda action:
        simulations[action][
            "total_cost"
        ]
    )

    return {

        "decision":
            decision,

        "action":
            ACTION_DESCRIPTIONS[
                decision
            ],

        "risk_score":
            round(
                risk_score,
                1
            ),

        "trust_score":
            trust_score,

        "decision_risk":
            decision_risk,

        "simulations":
            simulations
    }