# 04 — Applied Projects (Video Projects 1 & 2, Upgraded)

Covers Mosh's Project 1 (`03:55` Automation with Spreadsheets) and Project 2 (`04:10` Machine Learning) in a senior-engineer, zero-bloat format with pure Python stdlib so every pipeline is transparent, testable, and fast.

## 1. `automation_pipeline.py` (Project 1 — Batch Data Automation)
Instead of manually clicking cells in Excel, demonstrates a production-style ETL micro-pipeline:
- Generates/reads structured CSV transactions via `pathlib` + `csv.DictReader`
- Validates & transforms rows using `@dataclass` value objects
- Applies a 10% price correction, computes category summaries, and writes a clean output report

## 2. `ml_fundamentals.py` (Project 2 — Machine Learning Under the Hood)
Instead of treating `scikit-learn` as a magic black box, implements the exact 5-step ML workflow in ~70 lines of pure Python:
1. Feature/Label dataset (music-genre preference by age & listening profile — mirroring the video!)
2. Deterministic `train_test_split`
3. Feature normalization (min-max scaling)
4. `KNNClassifier` (`fit` / `predict` using Euclidean distance)
5. Accuracy score evaluation & model JSON serialization (analogous to `joblib.dump`)

---
**Reading Sequence:** [← 03 Concurrency & Async](../03_concurrency_and_async/README.md) | [Index](../README.md) | [Next: 05 Django Under the Hood →](../05_django_under_the_hood/README.md)
