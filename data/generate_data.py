"""Dataset generation (from Assignment 1).

Usage:  python data/generate_data.py
Writes train_A, train_AB, test_A, test_B and test_C as CSV files into data/.

The datasets differ in their decision boundary (drift experiment):
  A : label = x1 + x2 > 0 (noise 0.35)
  B : label = x1 - x2 > 0 (noise 0.35)
  C : label = x1 + 0.8 * x2 > 0 (noise 0.55)
  AB: half of A and half of B
"""

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT
FEATURE_COLUMNS = ["x1", "x2"]
TARGET_COLUMN = "label"


def make_data(n, seed, kind):
    rng = np.random.default_rng(seed)

    if kind == "train_A":
        x1 = rng.normal(0, 1, n)
        x2 = rng.normal(0, 1, n)
        label = ((x1 + x2 + rng.normal(0, 0.35, n)) > 0).astype(int)

    elif kind == "test_A":
        x1 = rng.normal(0, 1, n)
        x2 = rng.normal(0, 1, n)
        label = ((x1 + x2 + rng.normal(0, 0.35, n)) > 0).astype(int)

    elif kind == "test_B":
        x1 = rng.normal(0, 1, n)
        x2 = rng.normal(0, 1, n)
        label = ((x1 - x2 + rng.normal(0, 0.35, n)) > 0).astype(int)

    elif kind == "train_AB":
        a = make_data(n // 2, seed, "train_A")
        b = make_data(n - n // 2, seed + 1, "test_B")
        return pd.concat([a, b], ignore_index=True)

    elif kind == "test_C":
        x1 = rng.normal(0, 1, n)
        x2 = rng.normal(0, 1, n)
        label = ((x1 + 0.8 * x2 + rng.normal(0, 0.55, n)) > 0).astype(int)

    else:
        raise ValueError(kind)
    return pd.DataFrame({"x1": x1, "x2": x2, "label": label})


# name -> (rows, seed); the name is also the generator kind
DATASETS = {
    "train_A": (800, 1),
    "test_A": (400, 2),
    "test_B": (400, 3),
    "train_AB": (800, 4),
    "test_C": (400, 5),
}


def generate_data(out_dir=ROOT):
    """Write all datasets to out_dir and return {name: path}."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, (n, seed) in DATASETS.items():
        path = out_dir / f"{name}.csv"
        make_data(n, seed, name).to_csv(path, index=False)
        paths[name] = path
    return paths


def main():
    for name, path in generate_data().items():
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
