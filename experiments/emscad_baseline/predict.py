"""
EMSCAD Baseline Inference Script
Loads trained TF-IDF + Logistic Regression pipeline and evaluates an input job posting.

Usage:
    python experiments/emscad_baseline/predict.py path/to/posting.json
    python experiments/emscad_baseline/predict.py --file path/to/posting.txt
    python experiments/emscad_baseline/predict.py --interactive
"""

import argparse
import json
import sys
from pathlib import Path
import joblib

# Fields utilized during training in train.py
TEXT_FIELDS = ["title", "company_profile", "description", "requirements"]

DISCLAIMER_TEXT = (
    "DISCLAIMER (StudentShield Research Prototype):\n"
    "This prediction is produced by an experimental text classifier trained on the\n"
    "historical EMSCAD (2012-2014) dataset. It assesses statistical text pattern similarity\n"
    "only and is NOT definitive proof that an offer is genuine or fraudulent.\n"
    "Crucially, it has NOT been validated for modern Indian recruitment scams.\n"
    "Per StudentShield architecture (PROJECT_RULES.md Section 5), final decisions should rely on\n"
    "deterministic verification signals (GSTIN Luhn, MCA registry cross-checks, WHOIS domain age,\n"
    "and Neo4j identifier clustering). The final decision always rests with the student."
)


def load_model(model_path: Path):
    """Load the serialized scikit-learn pipeline."""
    if not model_path.exists():
        raise FileNotFoundError(
            f"Trained model not found at '{model_path}'. "
            f"Please run 'python experiments/emscad_baseline/train.py' first."
        )
    return joblib.load(model_path)


def construct_feature_text(
    title: str = "",
    company_profile: str = "",
    description: str = "",
    requirements: str = "",
) -> str:
    """
    Replicate the exact text feature construction used in train.py:
    df["title"] + " " + df["company_profile"] + " " + df["description"] + " " + df["requirements"]
    """
    # Impute missing/None values with empty strings
    t = str(title or "").strip()
    cp = str(company_profile or "").strip()
    d = str(description or "").strip()
    r = str(requirements or "").strip()

    combined = f"{t} {cp} {d} {r}".strip()
    return combined


def parse_input_file(file_path: Path) -> tuple[str, dict]:
    """
    Parse an input file (JSON or raw text) and construct feature text.
    Returns (feature_text, raw_fields_dict).
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Specified input file does not exist: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Specified path is not a file: {file_path}")

    raw_content = file_path.read_text(encoding="utf-8").strip()
    if not raw_content:
        raise ValueError(f"Input file '{file_path}' is empty.")

    # Attempt to parse as JSON first
    try:
        data = json.loads(raw_content)
        if isinstance(data, dict):
            # Check if standard fields exist
            fields = {
                "title": data.get("title", ""),
                "company_profile": data.get("company_profile", ""),
                "description": data.get("description", data.get("text", "")),
                "requirements": data.get("requirements", ""),
            }
            feature_text = construct_feature_text(
                title=fields["title"],
                company_profile=fields["company_profile"],
                description=fields["description"],
                requirements=fields["requirements"],
            )
            return feature_text, fields
    except json.JSONDecodeError:
        pass

    # Fallback to plain text: treat entire text as job description
    fields = {
        "title": "",
        "company_profile": "",
        "description": raw_content,
        "requirements": "",
    }
    feature_text = construct_feature_text(description=raw_content)
    return feature_text, fields


def predict_posting(pipeline, feature_text: str):
    """Run prediction on the constructed text feature."""
    if not feature_text or feature_text.isspace():
        raise ValueError("Cannot predict on empty text. All input text fields were blank.")

    # Pipeline expects an iterable of documents
    documents = [feature_text]
    prediction = int(pipeline.predict(documents)[0])
    probabilities = pipeline.predict_proba(documents)[0]

    prob_legit = float(probabilities[0])
    prob_fraud = float(probabilities[1])

    return {
        "prediction_class": prediction,
        "label": "FRAUDULENT" if prediction == 1 else "LEGITIMATE",
        "fraud_probability": prob_fraud,
        "legitimate_probability": prob_legit,
    }


def interactive_mode(pipeline):
    """Prompt the user for job posting fields interactively."""
    print("\n--- StudentShield EMSCAD Baseline: Interactive Mode ---")
    print("Enter the posting details below (press Enter to skip optional fields).\n")

    try:
        title = input("Job Title: ").strip()
        company_profile = input("Company Profile (optional): ").strip()
        description = input("Job Description (or main text): ").strip()
        requirements = input("Requirements (optional): ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nInput cancelled.")
        sys.exit(0)

    feature_text = construct_feature_text(
        title=title,
        company_profile=company_profile,
        description=description,
        requirements=requirements,
    )

    if not feature_text:
        print("\n[Error] At least one field must contain text to perform prediction.")
        sys.exit(1)

    result = predict_posting(pipeline, feature_text)
    display_results(result, source="Interactive Input")


def display_results(result: dict, source: str):
    """Format and display prediction results and disclaimer."""
    print("\n" + "=" * 70)
    print("EMSCAD BASELINE PREDICTION RESULT")
    print("=" * 70)
    print(f"Source: {source}")
    print(f"Predicted Class:     {result['prediction_class']} ({result['label']})")
    print(f"Fraud Probability:   {result['fraud_probability']:.4f} ({result['fraud_probability'] * 100:.2f}%)")
    print(f"Legit Probability:   {result['legitimate_probability']:.4f} ({result['legitimate_probability'] * 100:.2f}%)")
    print("-" * 70)
    print(DISCLAIMER_TEXT)
    print("=" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Predict whether a job posting resembles fraudulent EMSCAD postings.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "file_pos",
        nargs="?",
        default=None,
        help="Path to job posting file (JSON or TXT).",
    )
    parser.add_argument(
        "-f",
        "--file",
        dest="file_opt",
        default=None,
        help="Path to job posting file (JSON or TXT).",
    )
    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Run in interactive prompt mode.",
    )
    parser.add_argument(
        "--model-path",
        default=None,
        help="Custom path to model.joblib (default: experiments/emscad_baseline/model.joblib).",
    )

    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent.parent
    default_model_path = project_root / "experiments" / "emscad_baseline" / "model.joblib"
    model_path = Path(args.model_path) if args.model_path else default_model_path

    # 1. Load pipeline
    try:
        pipeline = load_model(model_path)
    except FileNotFoundError as err:
        print(f"\n[Error] {err}", file=sys.stderr)
        sys.exit(1)
    except Exception as err:
        print(f"\n[Error] Failed to load model from '{model_path}': {err}", file=sys.stderr)
        sys.exit(1)

    # 2. Determine execution mode
    target_file = args.file_opt or args.file_pos

    if args.interactive:
        interactive_mode(pipeline)
        return

    if not target_file:
        print("\n[Notice] No input file supplied. Launching interactive mode.")
        print("Run with '--help' to see command-line options.\n")
        interactive_mode(pipeline)
        return

    # 3. Process input file
    input_path = Path(target_file)
    try:
        feature_text, fields_dict = parse_input_file(input_path)
        result = predict_posting(pipeline, feature_text)
        display_results(result, source=str(input_path))
    except FileNotFoundError as err:
        print(f"\n[File Error] {err}", file=sys.stderr)
        sys.exit(2)
    except ValueError as err:
        print(f"\n[Validation Error] {err}", file=sys.stderr)
        sys.exit(3)
    except Exception as err:
        print(f"\n[Unexpected Error] {err}", file=sys.stderr)
        sys.exit(4)


if __name__ == "__main__":
    main()
