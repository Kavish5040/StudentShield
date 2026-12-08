# EMSCAD Baseline Experiment

Reproducible text-classification baseline for detecting fraudulent job postings using the EMSCAD (Employment Scam Aegean Dataset) benchmark.

---

## 1. Overview & Objective

This experiment establishes a reproducible, deterministic machine-learning baseline on the EMSCAD dataset. It benchmarks a standard TF-IDF text representation combined with cost-sensitive Logistic Regression against a naive majority-class baseline to evaluate signal quality on genuine job scams before incorporating more complex architectures or rule-based heuristics.

In accordance with [PROJECT_RULES.md](file:///c:/Users/ASUS/StudentShield/StudentShield-1/PROJECT_RULES.md):
- This experiment is isolated to `experiments/emscad_baseline/` and does not modify the backend or frontend services.
- Deterministic graph matching and registry verification remain StudentShield's primary verification mechanisms; text models serve strictly as auxiliary risk signals.

---

## 2. Dataset & Imbalance Profile

- **Source Asset:** `data/raw/emscad/fake_job_postings.csv`
- **Target Label:** `fraudulent` (Binary: `0` = Legitimate, `1` = Fraudulent)
- **Input Fields Combined:**
  - `title`
  - `company_profile`
  - `description`
  - `requirements`

### Distribution & Severe Class Imbalance

| Split / Subset | Total Samples | Legitimate (`0`) | Fraudulent (`1`) | Fraud Prevalence | Imbalance Ratio |
|---|---|---|---|---|---|
| **Entire Dataset** | 17,880 | 17,014 | 866 | 4.84% | 19.65 : 1 |
| **Train Set (80%)** | 14,304 | 13,611 | 693 | 4.84% | 19.64 : 1 |
| **Test Set (20%)** | 3,576 | 3,403 | 173 | 4.84% | 19.67 : 1 |

Missing values in the four text attributes (e.g., missing company profiles or requirements) are imputed with empty strings `""` prior to whitespace concatenation.

---

## 3. Methodology

1. **Stratified Split:**
   - 80% Train (`n = 14,304`), 20% Test (`n = 3,576`).
   - Stratified on `fraudulent` using `random_state = 42` to guarantee exact representation of the minority class across splits.
   - Test partition was completely isolated during feature extraction and model fitting.

2. **Feature Extraction (`TfidfVectorizer`):**
   - Stripped English stop words (`stop_words="english"`).
   - Applied sublinear term frequency scaling (`sublinear_tf=True`) to dampen the effect of repetitive keywords.
   - Resulting vocabulary size: **85,882 tokens**.

3. **Classification Algorithm (`LogisticRegression`):**
   - `solver="lbfgs"`
   - `max_iter=1000`
   - `random_state=42`
   - **Cost-Sensitive Balancing:** `class_weight="balanced"` adjusts loss penalization inversely proportional to class frequencies ($w_j = \frac{n}{k \cdot n_j}$), penalizing false negatives ~19.6x more heavily than false positives.

4. **Reference Baseline:**
   - Naive majority-class classifier (`DummyClassifier(strategy="most_frequent")`) predicting legitimate (`0`) for 100% of test observations.

---

---

## 4. Empirical Evaluation Results Across Partition Strategies

To evaluate model reliability and guard against over-optimistic generalization claims caused by template repetition, we evaluated the TF-IDF + Logistic Regression pipeline under four distinct partition strategies. In all settings, preprocessing and TF-IDF feature extraction are fitted **strictly on the training split** and evaluated on the untouched test partition.

### Comparative Performance Matrix

| Evaluation Strategy | Test Size | Test Fraud | Fraud Precision | Fraud Recall | Fraud F1-Score | PR-AUC | ROC-AUC | Overall Accuracy |
|---|---|---|---|---|---|---|---|---|
| **1. Naive Majority Baseline** | 3,576 | 173 | `0.0000` | `0.0000` | `0.0000` | `0.0484` | `0.5000` | `0.9516` |
| **2. Random Split (Baseline)** | 3,576 | 173 | **`0.7806`** | **`0.8844`** | **`0.8293`** | **`0.9247`** | `0.9872` | `0.9824` |
| **3. Text-Grouped (Deduplicated)** | 3,576 | 173 | **`0.7143`** | **`0.8671`** | **`0.7833`** | **`0.8821`** | `0.9794` | `0.9768` |
| **4A. Company-Grouped (All Rows)** | 3,576 | 173 | **`0.5745`** | **`0.7803`** | **`0.6618`** | **`0.7974`** | `0.9642` | `0.9614` |
| **4B. Company-Grouped (Named Only)** | 2,915 | 56 | **`1.0000`** | **`0.1607`** | **`0.2769`** | **`0.2895`** | `0.8965` | `0.9839` |

---

### Detailed Confusion Matrices

#### 1. Preserved Random Split (with Duplicate Template Leakage)
- **Train:** 14,304 (13,611 Legit, 693 Fraud) | **Test:** 3,576 (3,403 Legit, 173 Fraud)
- **Leakage Audit:** 461 test rows (12.89%) and 40 test fraud rows (23.12%) are identical verbatim duplicates of training rows.
```
                 Predicted Legit (0)    Predicted Fraud (1)
Actual Legit (0)        3,360 (TN)               43 (FP)
Actual Fraud (1)           20 (FN)              153 (TP)
```

#### 2. Deduplicated Text-Grouped Split (Zero Text Overlap)
- **Train:** 14,304 (13,611 Legit, 693 Fraud) | **Test:** 3,576 (3,403 Legit, 173 Fraud)
- **Methodology:** Grouped by identical concatenated text using `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`. Exactly **0** unique texts overlap across splits.
```
                 Predicted Legit (0)    Predicted Fraud (1)
Actual Legit (0)        3,343 (TN)               60 (FP)
Actual Fraud (1)           23 (FN)              150 (TP)
```
*Analysis:* Eliminating duplicate template memorization drops precision from 78.06% to 71.43% and PR-AUC from 0.9247 to 0.8821. Recall remains solid at 86.71% (150 of 173 frauds detected).

#### 3A. Company-Profile Grouped Split (All Rows, Missing as Singletons)
- **Train:** 14,304 (13,611 Legit, 693 Fraud) | **Test:** 3,576 (3,403 Legit, 173 Fraud)
- **Methodology:** Postings with named company profiles are grouped so no company appears in both splits. Postings with missing/empty company profiles are assigned distinct singleton groups to avoid forming an artificial mega-cluster.
```
                 Predicted Legit (0)    Predicted Fraud (1)
Actual Legit (0)        3,303 (TN)              100 (FP)
Actual Fraud (1)           38 (FN)              135 (TP)
```
- **Measured Metrics:** Precision = 57.45%, Recall = 78.03%, F1 = 0.6618, PR-AUC = 0.7974.
- **Interpretation:** When tested across unseen company descriptions, false alarms more than double (43 $\to$ 100), reducing precision compared to the random baseline.

#### 3B. Company-Profile Grouped Split (Filtered: Non-Empty Profiles Only)
- **Subset Filter:** 14,572 records containing non-empty `company_profile` (14,293 Legit, 279 Fraud).
- **Train:** 11,657 (11,434 Legit, 223 Fraud) | **Test:** 2,915 (2,859 Legit, 56 Fraud).
- **Explanation of Sample Size Difference:** Experiments 1, 2, and 3A operate on all 17,880 dataset records (yielding 3,576 test rows for an 80/20 split). Experiment 3B excludes the 3,308 postings with missing company profiles ($17,880 - 3,308 = 14,572$). An 80/20 group split on these 14,572 rows yields 11,657 training and 2,915 test records.
- **Methodology:** Postings are grouped strictly by `company_profile` using `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`. Zero company profiles overlap between train and test.
```
                 Predicted Legit (0)    Predicted Fraud (1)
Actual Legit (0)        2,859 (TN)                0 (FP)
Actual Fraud (1)           47 (FN)                9 (TP)
```
- **Measured Metrics:** Precision = 100.0%, Recall = 16.07%, F1 = 0.2769, PR-AUC = 0.2895.
- **Interpretation:** When the model cannot memorize known company profiles, fraud recall plummets to 16.07% (missing 47 of 56 fraud cases). Furthermore, **67.78% (587 of 866) of fraudulent postings in EMSCAD completely omit company profiles**, meaning company-profile-based models cannot detect the majority of scam postings in this dataset.

---

## 5. Artifacts Generated

All artifacts are persisted within [experiments/emscad_baseline/](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/):
- [train.py](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/train.py): Original baseline training script (random stratified 80/20 split).
- [evaluate_splits.py](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/evaluate_splits.py): Evaluation suite running Random, Text-Grouped, and Company-Grouped partition benchmarks.
- [predict.py](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/predict.py): Inference CLI that loads the fitted model and scores job postings with probabilities, input validation, and research disclaimers.
- `model.joblib`: Serialized fitted `Pipeline` (TF-IDF vectorizer + trained Logistic Regression estimator from the baseline).
- [metrics.json](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/metrics.json): Original random split baseline metrics.
- [metrics_grouped.json](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/metrics_grouped.json): Comparative metrics across all 4 evaluation partition regimes.
- [sample_posting.json](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/sample_posting.json): Synthetic demo posting (benign development role) for testing and verification.
- [sample_fraud_posting.json](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/sample_fraud_posting.json): Synthetic demo posting (suspicious wire-transfer role) for testing and verification.

---

## 6. Critical Limitations & Evaluation Boundaries

1. **Template Memorization vs. True Generalization:** Standard random splitting overestimates performance because 23.1% of fraudulent test rows duplicate training templates. Deduplicating text groups provides a more honest estimate (F1: 0.7833, PR-AUC: 0.8821).
2. **Company Profile Blindspots:** 67.8% of fraudulent postings lack company profiles. For fraudulent postings that do provide company profiles, testing on unseen companies degrades recall to 16.07%, demonstrating that bag-of-words classifiers over-rely on known company phrasing.
3. **Geographic & Domain Gap (NOT Validated for India):** EMSCAD consists of historical Greek/US postings from 2012–2014. It contains zero modern Indian recruitment scam identifiers (e.g., WhatsApp interview summons, security fee demands, fake UPI handles, spoofed MCA CIN numbers). High performance on EMSCAD does **NOT** indicate readiness for Indian student protection.
4. **StudentShield Architectural Role:** These results reinforce the project constraint stated in [PROJECT_RULES.md Section 5](file:///c:/Users/ASUS/StudentShield/StudentShield-1/PROJECT_RULES.md): text classifiers cannot serve as standalone arbiters. They must function strictly as secondary risk indicators alongside deterministic graph verification (GSTIN Luhn check, MCA registry cross-checks, WHOIS domain age, and Neo4j identifier clustering).

---

## 7. How to Reproduce & Run Demo

### Step 1: Run Full Reliability Evaluation Suite (All Partitions)

To execute all comparative splits (Random, Text-Grouped, Company-Grouped) and regenerate [metrics_grouped.json](file:///c:/Users/ASUS/StudentShield/StudentShield-1/experiments/emscad_baseline/metrics_grouped.json):

```powershell
python experiments/emscad_baseline/evaluate_splits.py
```

### Step 2: Train Original Baseline Model (Optional)

```powershell
python experiments/emscad_baseline/train.py
```

### Step 3: Run Inference Demo on Synthetic Samples

```powershell
# Evaluate synthetic legitimate posting
python experiments/emscad_baseline/predict.py experiments/emscad_baseline/sample_posting.json

# Evaluate synthetic fraudulent posting
python experiments/emscad_baseline/predict.py experiments/emscad_baseline/sample_fraud_posting.json
```

### Step 4: Interactive CLI Mode

```powershell
python experiments/emscad_baseline/predict.py --interactive
```

### Dependencies
- Python >= 3.10
- `scikit-learn >= 1.4`
- `pandas >= 2.0`
- `joblib >= 1.3`
- `numpy >= 1.24`


