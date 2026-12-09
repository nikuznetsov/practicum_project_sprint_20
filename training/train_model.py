"""Подготовка предоставленной модели; студенту выполнять этот файл не требуется."""

from importlib.metadata import version
import hashlib
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


ROOT = Path(__file__).resolve().parents[1]
FEATURES = [
    "cement_kg_m3", "slag_kg_m3", "fly_ash_kg_m3", "water_kg_m3",
    "superplasticizer_kg_m3", "coarse_aggregate_kg_m3",
    "fine_aggregate_kg_m3", "age_days",
]


def main():
    source = ROOT / "training" / "concrete.csv"
    raw = pd.read_csv(source)
    assert list(raw.columns) == FEATURES + ["strength_mpa"]
    assert not raw.isna().any().any()
    data = raw.drop_duplicates().reset_index(drop=True)
    train, test = train_test_split(data, test_size=0.2, random_state=42)
    model = Pipeline([
        ("regressor", RandomForestRegressor(
            n_estimators=100, max_depth=12, min_samples_leaf=2,
            random_state=42, n_jobs=1,
        )),
    ])
    model.fit(train[FEATURES], train["strength_mpa"])
    predictions = model.predict(test[FEATURES])
    assert (predictions > 0).all()
    joblib.dump(model, ROOT / "concrete_strength_pipeline.joblib", compress=3)
    metrics = {
        "source_rows": len(raw),
        "duplicate_rows_removed": len(raw) - len(data),
        "train_rows": len(train), "test_rows": len(test),
        "random_state": 42,
        "mae_mpa": float(mean_absolute_error(test["strength_mpa"], predictions)),
        "r2": float(r2_score(test["strength_mpa"], predictions)),
        "training_data_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "model_sha256": hashlib.sha256((ROOT / "concrete_strength_pipeline.joblib").read_bytes()).hexdigest(),
        "versions": {name: version(name) for name in ["scikit-learn", "pandas", "numpy", "joblib"]},
        "controls": [],
    }
    examples = ROOT / "examples"
    examples.mkdir(exist_ok=True)
    control_rows = [
        test.iloc[0],
        test.loc[test["fly_ash_kg_m3"] > 0].iloc[0],
        test.loc[test["strength_mpa"].idxmax()],
    ]
    for index, row in enumerate(control_rows):
        payload = row[FEATURES].to_dict()
        payload["age_days"] = int(payload["age_days"])
        filename = f"mix_{index + 1}.json"
        (examples / filename).write_text(json.dumps(payload, indent=2) + "\n")
        actual = model.predict(pd.DataFrame([payload], columns=FEATURES))[0]
        metrics["controls"].append({
            "file": filename, "strength_mpa": round(float(actual), 2),
        })
    invalid = json.loads((examples / "mix_1.json").read_text())
    invalid["age_days"] = 0
    (examples / "mix_invalid.json").write_text(json.dumps(invalid, indent=2) + "\n")
    (ROOT / "training" / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
