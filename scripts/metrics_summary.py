"""Print models/metrics.json as a markdown table (used for the GitHub job summary).

Usage:  python scripts/metrics_summary.py >> "$GITHUB_STEP_SUMMARY"
"""

import json
import sys
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("models/metrics.json")
metrics = json.loads(path.read_text())

print("### Model evaluation metrics\n")
print("| Trained on | Tested on | Accuracy | Precision | Recall | F1 |")
print("| --- | --- | --- | --- | --- | --- |")
for train_name, per_test in metrics.items():
    for test_name, m in per_test.items():
        print(
            f"| {train_name} | {test_name} | {m['accuracy']:.3f} | "
            f"{m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} |"
        )
