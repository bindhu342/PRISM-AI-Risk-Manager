import os
import joblib
import pandas as pd


MODEL_PATH = os.path.join(
    "models",
    "risk_model.joblib"
)


print("=" * 60)
print("PRISM MODEL TEST")
print("=" * 60)


artifact = joblib.load(
    MODEL_PATH
)


if not isinstance(artifact, dict):
    raise TypeError(
        "Invalid model artifact. "
        "Please retrain using train_model.py."
    )


required_keys = [
    "model",
    "scaler",
    "features"
]


for key in required_keys:

    if key not in artifact:

        raise KeyError(
            f"Model artifact is missing '{key}'. "
            "Please run train_model.py again."
        )


model = artifact["model"]
scaler = artifact["scaler"]
features = artifact["features"]


print("\nModel loaded successfully.")

print(
    "Model:",
    artifact.get(
        "model_name",
        "Unknown"
    )
)

print(
    "Number of features:",
    len(features)
)


transaction = {
    "Time": 54000,
    "V1": -1.2,
    "V2": 0.8,
    "V3": -1.5,
    "V4": 1.2,
    "V5": -0.4,
    "V6": 0.2,
    "V7": -0.8,
    "V8": 0.1,
    "V9": -0.5,
    "V10": -1.1,
    "V11": 0.7,
    "V12": -1.3,
    "V13": 0.2,
    "V14": -1.5,
    "V15": 0.4,
    "V16": -0.8,
    "V17": -1.0,
    "V18": 0.3,
    "V19": 0.1,
    "V20": 0.2,
    "V21": 0.1,
    "V22": -0.2,
    "V23": 0.1,
    "V24": 0.0,
    "V25": 0.1,
    "V26": -0.1,
    "V27": 0.1,
    "V28": 0.05,
    "Amount": 1500
}


data = {}

for feature in features:

    data[feature] = float(
        transaction.get(
            feature,
            0.0
        )
    )


X = pd.DataFrame(
    [data],
    columns=features
)


X_scaled = scaler.transform(
    X
)


probability = model.predict_proba(
    X_scaled
)[0][1]


prediction = model.predict(
    X_scaled
)[0]


print("\n==============================")

print(
    "Fraud probability:",
    f"{probability * 100:.4f}%"
)

print(
    "Prediction:",
    "FRAUD"
    if prediction == 1
    else "LEGITIMATE"
)

print(
    "ROC-AUC:",
    artifact.get(
        "roc_auc",
        "N/A"
    )
)

print(
    "PR-AUC:",
    artifact.get(
        "pr_auc",
        "N/A"
    )
)

print("==============================")