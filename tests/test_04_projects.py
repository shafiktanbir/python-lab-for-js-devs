from __future__ import annotations

from pathlib import Path

from conftest import load_lab_module


def test_automation_csv_pipeline(tmp_path: Path) -> None:
    mod = load_lab_module("04_applied_projects/automation_pipeline.py")
    src = tmp_path / "in.csv"
    dst = tmp_path / "out.csv"
    src.write_text("tx_id,product,price\nT1,Desk,100.00\nT2,Desk,50.00\n", encoding="utf-8")

    summary = mod.process_transactions_csv(src, dst, discount_rate=0.10)
    assert summary == {"Desk": 135.0}
    assert dst.exists()
    assert "90.00" in dst.read_text(encoding="utf-8")


def test_pure_python_knn_classifier(tmp_path: Path) -> None:
    mod = load_lab_module("04_applied_projects/ml_fundamentals.py")
    dataset = mod.build_music_dataset()
    train, test = mod.train_test_split(dataset, test_ratio=0.25, seed=7)
    model = mod.KNNClassifier(k=3).fit(train)
    assert model.score(test) >= 0.6
    assert model.predict_one([22.0, 1.0]) == "HipHop"

    model_file = tmp_path / "model.json"
    model.save(model_file)
    assert model_file.exists()
