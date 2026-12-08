"""
EMSCAD Baseline Experiment
Reproducible baseline model for EMSCAD fake job postings dataset.

Dataset: data/raw/emscad/fake_job_postings.csv
Target: fraudulent (0 = legitimate, 1 = fraudulent)
Features: Concatenated text fields (title, company_profile, description, requirements)
Model: scikit-learn Pipeline(TfidfVectorizer + LogisticRegression(class_weight='balanced'))
"""

import json
import os
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

RANDOM_SEED = 42
TEST_SIZE = 0.20
TEXT_FIELDS = ["title", "company_profile", "description", "requirements"]
TARGET_FIELD = "fraudulent"


def load_and_preprocess_data(dataset_path: Path):
    """Load dataset, handle missing values, and combine specified text fields."""
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found at expected path: {dataset_path}")

    df = pd.read_csv(dataset_path)

    # Impute missing values with empty string for specified text fields
    for field in TEXT_FIELDS:
        if field not in df.columns:
            raise KeyError(f"Missing required text field '{field}' in dataset columns.")
        df[field] = df[field].fillna("").astype(str)

    if TARGET_FIELD not in df.columns:
        raise KeyError(f"Target column '{TARGET_FIELD}' not found in dataset columns.")

    # Combine text fields with space separator
    X = (
        df["title"]
        + " "
        + df["company_profile"]
        + " "
        + df["description"]
        + " "
        + df["requirements"]
    )
    y = df[TARGET_FIELD].astype(int)

    return df, X, y


def train_and_evaluate(dataset_path: Path, output_dir: Path):
    """Run stratified split, train pipeline, evaluate against baseline, and save artifacts."""
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("EMSCAD BASELINE EXPERIMENT: TF-IDF + LOGISTIC REGRESSION")
    print("=" * 70)

    # 1. Load data
    print(f"\n[1/5] Loading data from {dataset_path}...")
    df, X, y = load_and_preprocess_data(dataset_path)

    total_records = len(df)
    class_counts = y.value_counts().to_dict()
    n_legit = class_counts.get(0, 0)
    n_fraud = class_counts.get(1, 0)
    fraud_rate = n_fraud / total_records

    print(f"Total postings: {total_records}")
    print(f"Class 0 (Legitimate): {n_legit:,} ({1 - fraud_rate:.2%})")
    print(f"Class 1 (Fraudulent): {n_fraud:,} ({fraud_rate:.2%})")
    print(f"Imbalance ratio: {n_legit / n_fraud:.2f} : 1")

    # 2. Stratified train/test split
    print(f"\n[2/5] Creating stratified 80/20 split (seed={RANDOM_SEED})...")
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_SEED,
        stratify=y,
    )

    train_legit = int((y_train == 0).sum())
    train_fraud = int((y_train == 1).sum())
    test_legit = int((y_test == 0).sum())
    test_fraud = int((y_test == 1).sum())

    print(f"Train set: {len(X_train):,} postings (Legit: {train_legit:,}, Fraud: {train_fraud:,})")
    print(f"Test set:  {len(X_test):,} postings (Legit: {test_legit:,}, Fraud: {test_fraud:,})")

    # 3. Build & fit pipeline
    print("\n[3/5] Fitting TF-IDF + LogisticRegression(class_weight='balanced') pipeline...")
    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(stop_words="english", sublinear_tf=True)),
            (
                "clf",
                LogisticRegression(
                    class_weight="balanced",
                    random_state=RANDOM_SEED,
                    max_iter=1000,
                    solver="lbfgs",
                ),
            ),
        ]
    )

    pipeline.fit(X_train, y_train)
    print("Model training completed successfully.")

    # 4. Evaluate on untouched test set
    print("\n[4/5] Evaluating on untouched test set...")
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    # Metrics for Model
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    prec = precision_score(y_test, y_pred, pos_label=1)
    rec = recall_score(y_test, y_pred, pos_label=1)
    f1 = f1_score(y_test, y_pred, pos_label=1)
    pr_auc = average_precision_score(y_test, y_prob)
    roc_auc = roc_auc_score(y_test, y_prob)
    acc = accuracy_score(y_test, y_pred)

    # Metrics for Majority-Class Baseline (predicts 0 for all instances)
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit(X_train, y_train)
    y_dummy_pred = dummy.predict(X_test)
    y_dummy_prob = dummy.predict_proba(X_test)[:, 1]

    dummy_cm = confusion_matrix(y_test, y_dummy_pred)
    d_tn, d_fp, d_fn, d_tp = dummy_cm.ravel()
    dummy_prec = precision_score(y_test, y_dummy_pred, pos_label=1, zero_division=0)
    dummy_rec = recall_score(y_test, y_dummy_pred, pos_label=1, zero_division=0)
    dummy_f1 = f1_score(y_test, y_dummy_pred, pos_label=1, zero_division=0)
    dummy_pr_auc = average_precision_score(y_test, y_dummy_prob)
    dummy_acc = accuracy_score(y_test, y_dummy_pred)

    print("\n--- RESULTS ON UNTOUCHED TEST SET ---")
    print(f"{'Metric':<30} | {'Majority Baseline':<18} | {'TF-IDF + LogReg (Balanced)':<25}")
    print("-" * 78)
    print(f"{'Fraud Precision (Class 1)':<30} | {dummy_prec:<18.4f} | {prec:<25.4f}")
    print(f"{'Fraud Recall (Class 1)':<30} | {dummy_rec:<18.4f} | {rec:<25.4f}")
    print(f"{'Fraud F1-Score (Class 1)':<30} | {dummy_f1:<18.4f} | {f1:<25.4f}")
    print(f"{'Average Precision (PR-AUC)':<30} | {dummy_pr_auc:<18.4f} | {pr_auc:<25.4f}")
    print(f"{'ROC-AUC':<30} | {'0.5000':<18} | {roc_auc:<25.4f}")
    print(f"{'Overall Accuracy':<30} | {dummy_acc:<18.4f} | {acc:<25.4f}")
    print("-" * 78)

    print("\nConfusion Matrix (Model):")
    print(f"  TN={tn:,} (Correct Legit)  | FP={fp:,} (Legit flagged as Fraud)")
    print(f"  FN={fn:,} (Missed Fraud)   | TP={tp:,} (Detected Fraud)")

    print("\nConfusion Matrix (Majority-Class Baseline):")
    print(f"  TN={d_tn:,} (Correct Legit)  | FP={d_fp:,}")
    print(f"  FN={d_fn:,} (Missed Fraud)   | TP={d_tp:,}")

    # 5. Save artifacts
    print(f"\n[5/5] Saving artifacts to {output_dir}...")
    model_path = output_dir / "model.joblib"
    metrics_path = output_dir / "metrics.json"

    joblib.dump(pipeline, model_path)
    print(f"Saved fitted model to: {model_path}")

    metrics_data = {
        "dataset": {
            "path": str(dataset_path).replace("\\", "/"),
            "total_samples": total_records,
            "legitimate_samples": n_legit,
            "fraudulent_samples": n_fraud,
            "fraud_rate": fraud_rate,
            "imbalance_ratio": float(n_legit / n_fraud),
        },
        "split": {
            "test_size": TEST_SIZE,
            "random_seed": RANDOM_SEED,
            "stratified": True,
            "train_samples": len(X_train),
            "train_legitimate": train_legit,
            "train_fraudulent": train_fraud,
            "test_samples": len(X_test),
            "test_legitimate": test_legit,
            "test_fraudulent": test_fraud,
        },
        "features": {
            "text_fields": TEXT_FIELDS,
            "vectorizer": "TfidfVectorizer(stop_words='english', sublinear_tf=True)",
            "vocabulary_size": len(pipeline.named_steps["tfidf"].vocabulary_),
        },
        "model": {
            "algorithm": "LogisticRegression",
            "class_weight": "balanced",
            "solver": "lbfgs",
            "max_iter": 1000,
            "random_state": RANDOM_SEED,
        },
        "evaluation_metrics": {
            "fraud_class": {
                "precision": float(prec),
                "recall": float(rec),
                "f1_score": float(f1),
            },
            "pr_auc": float(pr_auc),
            "roc_auc": float(roc_auc),
            "accuracy": float(acc),
            "confusion_matrix": {
                "true_negative": int(tn),
                "false_positive": int(fp),
                "false_negative": int(fn),
                "true_positive": int(tp),
                "matrix": cm.tolist(),
            },
        },
        "majority_class_baseline": {
            "strategy": "most_frequent (all 0s)",
            "fraud_precision": float(dummy_prec),
            "fraud_recall": float(dummy_rec),
            "fraud_f1_score": float(dummy_f1),
            "pr_auc": float(dummy_pr_auc),
            "accuracy": float(dummy_acc),
            "confusion_matrix": {
                "true_negative": int(d_tn),
                "false_positive": int(d_fp),
                "false_negative": int(d_fn),
                "true_positive": int(d_tp),
                "matrix": dummy_cm.tolist(),
            },
        },
    }

    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, indent=2)
    print(f"Saved metrics JSON to: {metrics_path}")

    print("\nExperiment completed successfully.")
    return metrics_data


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent.parent
    dataset_file = project_root / "data" / "raw" / "emscad" / "fake_job_postings.csv"
    output_directory = project_root / "experiments" / "emscad_baseline"

    train_and_evaluate(dataset_file, output_directory)
