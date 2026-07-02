"""
Offline evaluation for the customer intent classification pipeline.

Runs IntentClassifier against the 20 fixed test cases in test_cases.py and
reports classification accuracy.

Usage
-----
    python -m intent_router.evaluate

Requires GOOGLE_API_KEY in .env or the environment.
Results are written to intent_router/eval_results.csv and a summary is
printed to stdout.
"""

import csv
from pathlib import Path

from intent_router.classifier import IntentClassifier
from intent_router.test_cases import TEST_CASES


def main():
    classifier = IntentClassifier()
    rows = []
    correct = 0

    for case in TEST_CASES:
        result = classifier.classify(case["message"])
        is_correct = result.intent == case["expected_intent"]
        correct += int(is_correct)
        rows.append(
            {
                "message": case["message"],
                "expected_intent": case["expected_intent"].value,
                "predicted_intent": result.intent.value,
                "confidence": round(result.confidence, 3),
                "correct": is_correct,
            }
        )
        status = "OK" if is_correct else "MISS"
        print(f"[{status}] expected={case['expected_intent'].value:<10} "
              f"got={result.intent.value:<10} conf={result.confidence:.2f}  {case['message']}")

    out_path = Path(__file__).parent / "eval_results.csv"
    with out_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    accuracy = correct / len(TEST_CASES)
    print(f"\nAccuracy: {correct}/{len(TEST_CASES)} ({accuracy:.0%})")
    print(f"Results written to {out_path}")


if __name__ == "__main__":
    main()
