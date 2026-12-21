FROM python:3.12.16-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.lock ./
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY hackin_engine ./hackin_engine
ENV PYTHONPATH=/app

USER 10001:10001
EXPOSE 8001
CMD ["uvicorn", "hackin_engine.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8001"]
