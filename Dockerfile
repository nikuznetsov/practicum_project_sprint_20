FROM python:3.11-slim-trixie

WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY main.py concrete_strength_pipeline.joblib ./

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
