FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir scikit-learn pandas numpy joblib fastapi uvicorn pydantic flask requests python-dotenv
COPY src src
COPY api api
COPY web web
COPY models/model.pkl models/model.pkl
EXPOSE 8000 5001
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
