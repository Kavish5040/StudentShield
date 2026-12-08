"""
EMSCAD Reliability Evaluation Suite
Compares multiple evaluation partition strategies for the EMSCAD baseline:
1. Original Stratified Random Split (with known duplicate template leakage)
2. Deduplicated Text-Grouped Split (zero identical text overlap across splits)
3. Company-Profile Grouped Split (generalization to unseen company profiles)

Saves all split metrics to metrics_grouped.json for reproducible auditing.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.pipeline import Pipeline

RANDOM_SEED = 42
TEXT_FIELDS = ["title", "company_profile", "description", "requirements"]


def load_dataset(dataset_path: Path):
    """Load dataset, handle null values, and concatenate text features."""
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")

    df = pd.read_csv(dataset_path)
    for col in TEXT_FIELDS:
        df[col] = df[col].fillna("").astype(str)

    # Replicate exact text concatenation
    df["text"] = (
        df["title"]
        + " "
        + df["company_profile"]
        + " "
        + df["description"]
        + " "
        + df["requirements"]
    )
    df["fraudulent"] = df["fraudulent"].astype(int)
    return df


def fit_and_score(X_train, y_train, X_test, y_test):
    """Fit TF-IDF + LogisticRegression strictly on training set, then score on test set."""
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

    # Preprocessing and vectorizer vocabulary are fit ONLY on X_train
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()

    metrics = {
        "fraud_precision": float(precision_score(y_test, y_pred, pos_label=1, zero_division=0)),
        "fraud_recall": float(recall_score(y_test, y_pred, pos_label=1, zero_division=0)),
        "fraud_f1": float(f1_score(y_test, y_pred, pos_label=1, zero_division=0)),
        "pr_auc": float(average_precision_score(y_test, y_prob)),
        "roc_auc": float(roc_auc_score(y_test, y_prob)),
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
            "matrix": cm.tolist(),
        },
    }
    return metrics, pipeline


def run_evaluations(dataset_path: Path, output_file: Path):
    df = load_dataset(dataset_path)
    total_samples = len(df)
    total_legit = int((df["fraudulent"] == 0).sum())
    total_fraud = int((df["fraudulent"] == 1).sum())

    results = {
        "metadata": {
            "dataset": str(dataset_path).replace("\\", "/"),
            "total_samples": total_samples,
            "total_legitimate": total_legit,
            "total_fraudulent": total_fraud,
            "random_seed": RANDOM_SEED,
        },
        "experiments": {},
    }

    print("=" * 80)
    print("EMSCAD SPLIT RELIABILITY & GENERALIZATION EVALUATION")
    print("=" * 80)

    # --------------------------------------------------------------------------
    # Experiment 1: Preserved Original Stratified Random Split (80/20)
    # --------------------------------------------------------------------------
    print("\n[Experiment 1] Running Preserved Stratified Random Split (80/20)...")
    X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(
        df["text"],
        df["fraudulent"],
        test_size=0.20,
        random_state=RANDOM_SEED,
        stratify=df["fraudulent"],
    )

    # Quantify duplicate leakage in random split
    train_texts_r = set(X_train_r)
    test_texts_r = set(X_test_r)
    overlap_r = train_texts_r.intersection(test_texts_r)
    leakage_rows = int(X_test_r.isin(train_texts_r).sum())
    leakage_fraud = int((X_test_r.isin(train_texts_r) & (y_test_r == 1)).sum())

    m_random, _ = fit_and_score(X_train_r, y_train_r, X_test_r, y_test_r)
    results["experiments"]["random_split_baseline"] = {
        "description": "Original stratified random 80/20 split (preserves duplicate template leakage).",
        "split_sizes": {
            "train_samples": len(X_train_r),
            "train_legit": int((y_train_r == 0).sum()),
            "train_fraud": int((y_train_r == 1).sum()),
            "test_samples": len(X_test_r),
            "test_legit": int((y_test_r == 0).sum()),
            "test_fraud": int((y_test_r == 1).sum()),
        },
        "duplicate_leakage": {
            "overlapping_unique_texts": len(overlap_r),
            "test_rows_with_train_duplicate": leakage_rows,
            "test_rows_duplicate_rate": float(leakage_rows / len(X_test_r)),
            "test_fraud_with_train_duplicate": leakage_fraud,
            "test_fraud_duplicate_rate": float(leakage_fraud / (y_test_r == 1).sum()),
        },
        "metrics": m_random,
    }

    # --------------------------------------------------------------------------
    # Experiment 2: Deduplicated Text-Grouped Split
    # --------------------------------------------------------------------------
    print("\n[Experiment 2] Running Deduplicated Text-Grouped Split (StratifiedGroupKFold)...")
    sgkf_text = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    tr_idx_t, te_idx_t = next(sgkf_text.split(df["text"], df["fraudulent"], groups=df["text"]))

    X_train_t, y_train_t = df["text"].iloc[tr_idx_t], df["fraudulent"].iloc[tr_idx_t]
    X_test_t, y_test_t = df["text"].iloc[te_idx_t], df["fraudulent"].iloc[te_idx_t]

    overlap_t = set(X_train_t).intersection(set(X_test_t))

    m_text_grouped, _ = fit_and_score(X_train_t, y_train_t, X_test_t, y_test_t)
    results["experiments"]["text_grouped_deduplicated"] = {
        "description": "Grouped by identical concatenated text so zero duplicate postings cross boundaries.",
        "grouping_field": "concatenated_text",
        "split_sizes": {
            "train_samples": len(X_train_t),
            "train_legit": int((y_train_t == 0).sum()),
            "train_fraud": int((y_train_t == 1).sum()),
            "test_samples": len(X_test_t),
            "test_legit": int((y_test_t == 0).sum()),
            "test_fraud": int((y_test_t == 1).sum()),
        },
        "duplicate_leakage": {
            "overlapping_unique_texts": len(overlap_t),
            "test_rows_with_train_duplicate": 0,
            "test_rows_duplicate_rate": 0.0,
            "test_fraud_with_train_duplicate": 0,
            "test_fraud_duplicate_rate": 0.0,
        },
        "metrics": m_text_grouped,
    }

    # --------------------------------------------------------------------------
    # Experiment 3A: Company-Profile Grouped Split (All Rows, Missing as Singletons)
    # --------------------------------------------------------------------------
    print("\n[Experiment 3A] Running Company-Profile Grouped Split (All rows, missing as singletons)...")
    groups_all_cp = [
        f"missing_singleton_{i}" if cp.strip() == "" else cp.strip()
        for i, cp in enumerate(df["company_profile"])
    ]
    sgkf_cp_all = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    tr_idx_cpa, te_idx_cpa = next(sgkf_cp_all.split(df["text"], df["fraudulent"], groups=groups_all_cp))

    X_train_cpa, y_train_cpa = df["text"].iloc[tr_idx_cpa], df["fraudulent"].iloc[tr_idx_cpa]
    X_test_cpa, y_test_cpa = df["text"].iloc[te_idx_cpa], df["fraudulent"].iloc[te_idx_cpa]

    # Verify company profile overlap
    train_cps = set(df["company_profile"].iloc[tr_idx_cpa].str.strip()) - {""}
    test_cps = set(df["company_profile"].iloc[te_idx_cpa].str.strip()) - {""}
    cp_overlap = train_cps.intersection(test_cps)

    m_cp_all, _ = fit_and_score(X_train_cpa, y_train_cpa, X_test_cpa, y_test_cpa)
    results["experiments"]["company_profile_grouped_all"] = {
        "description": "Grouped on company_profile for named companies; missing profiles treated as unique singletons.",
        "split_sizes": {
            "train_samples": len(X_train_cpa),
            "train_legit": int((y_train_cpa == 0).sum()),
            "train_fraud": int((y_train_cpa == 1).sum()),
            "test_samples": len(X_test_cpa),
            "test_legit": int((y_test_cpa == 0).sum()),
            "test_fraud": int((y_test_cpa == 1).sum()),
        },
        "group_leakage": {
            "named_company_profiles_overlap": len(cp_overlap),
        },
        "metrics": m_cp_all,
    }

    # --------------------------------------------------------------------------
    # Experiment 3B: Company-Profile Grouped Split (Filtered: Only Non-Empty Profiles)
    # --------------------------------------------------------------------------
    print("\n[Experiment 3B] Running Company-Profile Grouped Split (Filtered non-empty profiles)...")
    df_named = df[df["company_profile"].str.strip() != ""].copy().reset_index(drop=True)
    sgkf_cp_filt = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    tr_idx_cpf, te_idx_cpf = next(sgkf_cp_filt.split(df_named["text"], df_named["fraudulent"], groups=df_named["company_profile"]))

    X_train_cpf, y_train_cpf = df_named["text"].iloc[tr_idx_cpf], df_named["fraudulent"].iloc[tr_idx_cpf]
    X_test_cpf, y_test_cpf = df_named["text"].iloc[te_idx_cpf], df_named["fraudulent"].iloc[te_idx_cpf]

    train_cps_f = set(df_named["company_profile"].iloc[tr_idx_cpf].str.strip())
    test_cps_f = set(df_named["company_profile"].iloc[te_idx_cpf].str.strip())
    cp_overlap_f = train_cps_f.intersection(test_cps_f)

    m_cp_filt, _ = fit_and_score(X_train_cpf, y_train_cpf, X_test_cpf, y_test_cpf)
    results["experiments"]["company_profile_grouped_non_empty_subset"] = {
        "description": "Evaluated strictly on the subset of postings with non-empty company_profile (unseen company profiles only).",
        "total_named_subset_samples": len(df_named),
        "split_sizes": {
            "train_samples": len(X_train_cpf),
            "train_legit": int((y_train_cpf == 0).sum()),
            "train_fraud": int((y_train_cpf == 1).sum()),
            "test_samples": len(X_test_cpf),
            "test_legit": int((y_test_cpf == 0).sum()),
            "test_fraud": int((y_test_cpf == 1).sum()),
        },
        "group_leakage": {
            "named_company_profiles_overlap": len(cp_overlap_f),
        },
        "omission_limitations": {
            "omitted_postings_missing_profile": total_samples - len(df_named),
            "omitted_fraud_postings_missing_profile": total_fraud - int(df_named["fraudulent"].sum()),
            "omitted_fraud_proportion": float((total_fraud - int(df_named["fraudulent"].sum())) / total_fraud),
        },
        "metrics": m_cp_filt,
    }

    # Save structured JSON
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\n[Saved] Grouped evaluation metrics saved to: {output_file}")

    # Print summary table
    print("\n" + "=" * 90)
    print("COMPARATIVE EVALUATION SUMMARY ACROSS PARTITIONS")
    print("=" * 90)
    print(
        f"{'Evaluation Strategy':<32} | {'Test Size':<10} | {'Fraud Rec':<10} | {'Fraud Prec':<11} | {'Fraud F1':<9} | {'PR-AUC':<8}"
    )
    print("-" * 90)
    for exp_key, name in [
        ("random_split_baseline", "1. Random Split (Baseline)"),
        ("text_grouped_deduplicated", "2. Text Grouped (Deduplicated)"),
        ("company_profile_grouped_all", "3A. Company Grouped (All Rows)"),
        ("company_profile_grouped_non_empty_subset", "3B. Company Grouped (Named Only)"),
    ]:
        m = results["experiments"][exp_key]["metrics"]
        sz = results["experiments"][exp_key]["split_sizes"]["test_samples"]
        print(
            f"{name:<32} | {sz:<10} | {m['fraud_recall']:<10.4f} | {m['fraud_precision']:<11.4f} | {m['fraud_f1']:<9.4f} | {m['pr_auc']:<8.4f}"
        )
    print("=" * 90)

    return results


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent.parent
    dataset_csv = project_root / "data" / "raw" / "emscad" / "fake_job_postings.csv"
    output_json = project_root / "experiments" / "emscad_baseline" / "metrics_grouped.json"

    run_evaluations(dataset_csv, output_json)
