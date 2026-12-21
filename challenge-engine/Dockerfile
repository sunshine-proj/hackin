# Build from the repository root: the image also carries the challenge schema and
# the challenges, which are the only definitions this service will run.
FROM python:3.12.16-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY challenge-engine/requirements.lock ./
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY challenge-engine/hackin_engine ./hackin_engine
COPY challenge-schema/hackin_challenges ./hackin_challenges
COPY challenges ./challenges
ENV PYTHONPATH=/app

USER 10001:10001
EXPOSE 8001
CMD ["uvicorn", "hackin_engine.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8001", "--ws-max-size", "65536"]
