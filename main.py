from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


MODEL_PATH = Path(__file__).resolve().with_name("concrete_strength_pipeline.joblib")
pipeline = joblib.load(MODEL_PATH)

app = FastAPI(title="Concrete Strength Prediction Service", version="1.0")


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, error: RequestValidationError):
    detail = [
        {"loc": item["loc"], "msg": item["msg"], "type": item["type"]}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


class ConcreteMix(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    cement_kg_m3: float = Field(ge=100, le=550)
    slag_kg_m3: float = Field(ge=0, le=400)
    fly_ash_kg_m3: float = Field(ge=0, le=250)
    water_kg_m3: float = Field(ge=100, le=300)
    superplasticizer_kg_m3: float = Field(ge=0, le=40)
    coarse_aggregate_kg_m3: float = Field(ge=700, le=1200)
    fine_aggregate_kg_m3: float = Field(ge=500, le=1100)
    age_days: int = Field(ge=1, le=365)


class StrengthPrediction(BaseModel):
    strength_mpa: float = Field(gt=0, allow_inf_nan=False)


@app.get("/")
def get_status() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/concrete/predict", response_model=StrengthPrediction)
def predict_strength(payload: ConcreteMix) -> StrengthPrediction:
    data = pd.DataFrame([payload.model_dump()], columns=pipeline.feature_names_in_)
    prediction = pipeline.predict(data)[0]
    return StrengthPrediction(strength_mpa=round(float(prediction), 2))
