"""
PRISM Behavior Engine

Analyzes transaction behavior against the customer's normal
transaction pattern and converts behavioral anomalies into
a quantitative risk signal.
"""

import math


def analyze_behavior(
    transaction: dict,
    user_profile: dict
) -> dict:

    amount = float(
        transaction.get(
            "amount",
            transaction.get("Amount", 0)
        )
    )

    avg_amount = float(
        user_profile.get(
            "avg_amount",
            amount if amount > 0 else 1
        )
    )

    std_amount = float(
        user_profile.get(
            "std_amount",
            0
        )
    )

    if avg_amount > 0:

        deviation_pct = (
            (amount - avg_amount)
            / avg_amount
        ) * 100

    else:

        deviation_pct = 0.0

    absolute_deviation = abs(
        deviation_pct
    )

    if std_amount > 0:

        z_score = (
            amount - avg_amount
        ) / std_amount

    else:

        z_score = 0.0

    flags = []

    behavior_risk = 0.0

    if absolute_deviation > 200:

        if deviation_pct > 0:

            flags.append(
                "Transaction amount is 3x+ the user's typical spend"
            )

        else:

            flags.append(
                "Transaction amount is significantly below the user's typical spend"
            )

        behavior_risk += 30

    elif absolute_deviation > 100:

        if deviation_pct > 0:

            flags.append(
                "Transaction amount is 2x+ the user's typical spend"
            )

        else:

            flags.append(
                "Transaction amount is substantially below the user's typical spend"
            )

        behavior_risk += 20

    elif absolute_deviation > 50:

        if deviation_pct > 0:

            flags.append(
                "Transaction amount is significantly above typical spend"
            )

        else:

            flags.append(
                "Transaction amount is significantly below typical spend"
            )

        behavior_risk += 10

    if abs(z_score) >= 3:

        flags.append(
            "Transaction amount is a strong statistical anomaly"
        )

        behavior_risk += 10

    elif abs(z_score) >= 2:

        flags.append(
            "Transaction amount is statistically unusual"
        )

        behavior_risk += 5

    if transaction.get(
        "is_new_device",
        False
    ):

        flags.append(
            "First transaction from this device"
        )

        behavior_risk += 15

    if transaction.get(
        "is_new_location",
        False
    ):

        flags.append(
            "First transaction from this location"
        )

        behavior_risk += 15

    txns_last_hour = int(
        transaction.get(
            "txns_last_hour",
            1
        )
    )

    if txns_last_hour >= 8:

        flags.append(
            "Unusually high transaction velocity in the last hour"
        )

        behavior_risk += 25

    elif txns_last_hour > 3:

        flags.append(
            "Elevated transaction velocity in the last hour"
        )

        behavior_risk += 15

    hour = int(
        transaction.get(
            "hour",
            12
        )
    )

    if hour in range(0, 5):

        flags.append(
            "Transaction occurring during atypical late-night hours"
        )

        behavior_risk += 15

    behavior_risk = min(
        100.0,
        behavior_risk
    )

    return {

        "deviation_pct":
            round(
                deviation_pct,
                1
            ),

        "absolute_deviation_pct":
            round(
                absolute_deviation,
                1
            ),

        "z_score":
            round(
                z_score,
                2
            ),

        "behavior_flags":
            flags,

        "behavior_risk_score":
            round(
                behavior_risk,
                1
            ),

        "is_anomalous":
            len(flags) > 0
    }