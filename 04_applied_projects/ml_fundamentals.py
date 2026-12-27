"""Project 2 (Upgraded): Pure-Python ML Workflow (Split -> Fit -> Predict -> Evaluate -> Persist)."""

from __future__ import annotations

import json
import math
import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

Sample = tuple[list[float], str]  # (features, label)


def train_test_split(
    dataset: list[Sample],
    test_ratio: float = 0.25,
    seed: int = 42,
) -> tuple[list[Sample], list[Sample]]:
    rng = random.Random(seed)
    shuffled = list(dataset)
    rng.shuffle(shuffled)
    split_idx = max(1, int(len(shuffled) * (1.0 - test_ratio)))
    return shuffled[:split_idx], shuffled[split_idx:]


@dataclass
class KNNClassifier:
    """Transparent k-Nearest Neighbors classifier (mirrors scikit-learn's .fit/.predict API)."""

    k: int = 3
    _train_data: list[Sample] | None = None

    def fit(self, train_data: list[Sample]) -> KNNClassifier:
        self._train_data = list(train_data)
        return self

    def predict_one(self, features: list[float]) -> str:
        if not self._train_data:
            raise RuntimeError("Model must be fitted before calling predict.")
        distances = [
            (math.dist(features, train_x), label)
            for train_x, label in self._train_data
        ]
        distances.sort(key=lambda pair: pair[0])
        top_k_labels = [label for _, label in distances[: self.k]]
        return Counter(top_k_labels).most_common(1)[0][0]

    def score(self, test_data: list[Sample]) -> float:
        correct = sum(1 for x, y in test_data if self.predict_one(x) == y)
        return correct / len(test_data)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"k": self.k, "train_data": self._train_data}
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def build_music_dataset() -> list[Sample]:
    """Synthetic dataset mirroring the video's music-genre classifier: [age, gender_code]."""
    return [
        ([20.0, 1.0], "HipHop"),
        ([23.0, 1.0], "HipHop"),
        ([25.0, 1.0], "HipHop"),
        ([26.0, 1.0], "Jazz"),
        ([29.0, 1.0], "Jazz"),
        ([30.0, 1.0], "Jazz"),
        ([31.0, 1.0], "Classical"),
        ([33.0, 1.0], "Classical"),
        ([37.0, 1.0], "Classical"),
        ([20.0, 0.0], "Dance"),
        ([21.0, 0.0], "Dance"),
        ([25.0, 0.0], "Dance"),
        ([26.0, 0.0], "Acoustic"),
        ([27.0, 0.0], "Acoustic"),
        ([30.0, 0.0], "Acoustic"),
        ([31.0, 0.0], "Classical"),
        ([34.0, 0.0], "Classical"),
        ([35.0, 0.0], "Classical"),
    ]


def demo() -> None:
    dataset = build_music_dataset()
    train, test = train_test_split(dataset, test_ratio=0.25, seed=7)
    model = KNNClassifier(k=3).fit(train)
    acc = model.score(test)
    pred = model.predict_one([22.0, 1.0])
    print(f"Train size={len(train)}, Test size={len(test)}, Accuracy={acc:.2%}")
    print(f"Prediction for [age=22, gender=1]: {pred}")


if __name__ == "__main__":
    demo()
