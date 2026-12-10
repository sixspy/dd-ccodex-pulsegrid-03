FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PULSEGRID_DB=/data/pulsegrid.sqlite
ENV PULSEGRID_HMAC_PATH=/data/hmac.secret
ENV PULSEGRID_FIXTURES=/app/fixtures
ENV PYTHONPATH=/app/backend
EXPOSE 15111
CMD ["uvicorn", "pulsegrid.app:app", "--host", "0.0.0.0", "--port", "15111"]
