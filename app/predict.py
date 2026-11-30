"""Command line prediction.

Usage:  python -m app.predict 0.5 -1.2
"""

from __future__ import annotations

import argparse
import json

from app.inference import ModelService
from app.train import DEFAULT_MODEL_PATH


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("features", nargs=2, type=float, help="x1 x2")
    parser.add_argument("--model", default=DEFAULT_MODEL_PATH)
    args = parser.parse_args()
    service = ModelService.load(args.model)
    print(json.dumps(service.predict(args.features)))


if __name__ == "__main__":
    main()
