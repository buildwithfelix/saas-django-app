from pathlib import Path

import joblib
import pandas as pd

# ml folder relative to this Python file, not relative to wherever you happen to run the command.
ML_DIR = Path(__file__).resolve().parent / "ml"

_model = joblib.load(ML_DIR / "loan_model.joblib")
_columns = joblib.load(ML_DIR / "model_columns.joblib")

def predict_loan(data: dict) -> dict:
    df = pd.DataFrame([data])
    df = pd.get_dummies(df, dtype=int)
    df = df.reindex(columns=_columns, fill_value=0)

    prediction = int(_model.predict(df)[0])
    probability = float(_model.predict_proba(df)[0][1])

    return {
        "prediction": prediction,
        "approved": prediction == 1, # approved is True  if model predicted class 1
        "probability": round(probability, 4),
    }