import os
import joblib
import pandas as pd


MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "models",
    "risk_model.joblib"
)


artifact = joblib.load(MODEL_PATH)

if not isinstance(artifact, dict):
    raise TypeError(
        "Invalid PRISM model artifact. "
        "Run train_model.py again."
    )


if "model" not in artifact:
    raise TypeError(
        "Model artifact does not contain a trained model. "
        "Run train_model.py again."
    )


if "scaler" not in artifact:
    raise TypeError(
        "Model artifact does not contain a scaler. "
        "Run train_model.py again."
    )


MODEL = artifact["model"]
SCALER = artifact["scaler"]


FEATURE_COLUMNS = artifact.get(
    "features",
    [
        "Time",
        "V1",
        "V2",
        "V3",
        "V4",
        "V5",
        "V6",
        "V7",
        "V8",
        "V9",
        "V10",
        "V11",
        "V12",
        "V13",
        "V14",
        "V15",
        "V16",
        "V17",
        "V18",
        "V19",
        "V20",
        "V21",
        "V22",
        "V23",
        "V24",
        "V25",
        "V26",
        "V27",
        "V28",
        "Amount"
    ]
)


def _prepare_ml_features(transaction):

    values = {}

    for feature in FEATURE_COLUMNS:

        if feature in transaction:

            value = transaction[feature]

        elif feature == "Amount":

            value = transaction.get(
                "amount",
                0.0
            )

        elif feature == "Time":

            value = transaction.get(
                "Time",
                transaction.get(
                    "hour",
                    12
                ) * 3600
            )

        else:

            value = 0.0

        try:

            values[feature] = float(value)

        except (
            TypeError,
            ValueError
        ):

            values[feature] = 0.0


    return pd.DataFrame(
        [values],
        columns=FEATURE_COLUMNS
    )


def calculate_ml_risk(transaction):

    X = _prepare_ml_features(
        transaction
    )

    try:

        X_scaled = SCALER.transform(
            X
        )

        probability = float(
            MODEL.predict_proba(
                X_scaled
            )[0][1]
        )

    except Exception as error:

        raise RuntimeError(
            "PRISM ML prediction failed: "
            f"{error}"
        )


    probability = max(
        0.0,
        min(
            probability,
            1.0
        )
    )

    ml_score = probability * 100.0


    if ml_score >= 80:

        ml_level = "CRITICAL"

    elif ml_score >= 60:

        ml_level = "HIGH"

    elif ml_score >= 30:

        ml_level = "MEDIUM"

    else:

        ml_level = "LOW"


    return {

        "fraud_probability":
            round(
                probability,
                6
            ),

        "ml_risk_score":
            round(
                ml_score,
                2
            ),

        "ml_risk_level":
            ml_level
    }


def compute_risk_score(
    transaction,
    user_profile
):

    ml_result = calculate_ml_risk(
        transaction
    )


    ml_score = ml_result[
        "ml_risk_score"
    ]


    amount = float(
        transaction.get(
            "amount",
            transaction.get(
                "Amount",
                0.0
            )
        )
    )


    avg_amount = float(
        user_profile.get(
            "avg_amount",
            amount if amount > 0 else 1.0
        )
    )


    if avg_amount > 0:

        deviation_ratio = abs(
            amount - avg_amount
        ) / avg_amount

    else:

        deviation_ratio = 0.0


    amount_risk = min(
        deviation_ratio * 30.0,
        35.0
    )


    if transaction.get(
        "is_new_device",
        False
    ):

        device_risk = 15.0

    else:

        device_risk = 0.0


    if transaction.get(
        "is_new_location",
        False
    ):

        location_risk = 15.0

    else:

        location_risk = 0.0


    txns_last_hour = int(
        transaction.get(
            "txns_last_hour",
            1
        )
    )


    if txns_last_hour >= 8:

        velocity_risk = 25.0

    elif txns_last_hour > 5:

        velocity_risk = 18.0

    elif txns_last_hour > 3:

        velocity_risk = 10.0

    else:

        velocity_risk = 0.0


    hour = int(
        transaction.get(
            "hour",
            12
        )
    )


    if hour in range(0, 5):

        late_night_risk = 15.0

    else:

        late_night_risk = 0.0


    behavioral_score = min(
        100.0,
        amount_risk
        + device_risk
        + location_risk
        + velocity_risk
        + late_night_risk
    )


    total_score = min(
        100.0,
        (
            ml_score * 0.45
        )
        +
        (
            behavioral_score * 0.55
        )
    )


    if total_score >= 80:

        risk_level = "CRITICAL"

    elif total_score >= 60:

        risk_level = "HIGH"

    elif total_score >= 30:

        risk_level = "MEDIUM"

    else:

        risk_level = "LOW"


    components = {

        "ML Fraud Risk":
            round(
                ml_score * 0.45,
                2
            ),

        "Amount Deviation":
            round(
                amount_risk * 0.55,
                2
            ),

        "New Device":
            round(
                device_risk * 0.55,
                2
            ),

        "New Location":
            round(
                location_risk * 0.55,
                2
            ),

        "Transaction Velocity":
            round(
                velocity_risk * 0.55,
                2
            ),

        "Late Night Activity":
            round(
                late_night_risk * 0.55,
                2
            )
    }


    return {

        "total_score":
            round(
                total_score,
                2
            ),

        "risk_score":
            round(
                total_score,
                2
            ),

        "ml_risk_score":
            round(
                ml_score,
                2
            ),

        "fraud_probability":
            round(
                ml_result[
                    "fraud_probability"
                ],
                6
            ),

        "risk_level":
            risk_level,

        "behavioral_risk_score":
            round(
                behavioral_score,
                2
            ),

        "components":
            components,

        "ml_risk_level":
            ml_result[
                "ml_risk_level"
            ]
    }