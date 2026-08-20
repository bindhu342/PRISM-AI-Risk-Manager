import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score
)


DATA_PATH = "data/creditcard.csv"
MODEL_PATH = "models/risk_model.joblib"

os.makedirs("models", exist_ok=True)

print("=" * 60)
print("PRISM FRAUD MODEL TRAINING")
print("=" * 60)

print("\nLoading dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)

X = df.drop("Class", axis=1)
y = df["Class"]

print("\nClass distribution:")
print(y.value_counts())

FEATURES = list(X.columns)

print("\nFeatures used:")

for feature in FEATURES:
    print(" -", feature)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

print("\nScaling features...")

scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("\nTraining Logistic Regression...")

model = LogisticRegression(
    max_iter=3000,
    class_weight="balanced",
    solver="lbfgs",
    random_state=42
)

model.fit(
    X_train_scaled,
    y_train
)

predictions = model.predict(
    X_test_scaled
)

probabilities = model.predict_proba(
    X_test_scaled
)[:, 1]

print("\n")
print("=" * 30)
print("       MODEL RESULTS")
print("=" * 30)

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        predictions,
        digits=4,
        zero_division=0
    )
)

print("\nConfusion Matrix:")

print(
    confusion_matrix(
        y_test,
        predictions
    )
)

roc_auc = roc_auc_score(
    y_test,
    probabilities
)

pr_auc = average_precision_score(
    y_test,
    probabilities
)

print(
    "\nROC-AUC:",
    round(roc_auc, 4)
)

print(
    "PR-AUC:",
    round(pr_auc, 4)
)


artifact = {
    "model": model,
    "scaler": scaler,
    "features": FEATURES,
    "model_name": "LogisticRegression",
    "roc_auc": float(roc_auc),
    "pr_auc": float(pr_auc)
}

joblib.dump(
    artifact,
    MODEL_PATH
)

print("\n")
print("=" * 30)
print("MODEL SAVED")
print("=" * 30)

print(MODEL_PATH)