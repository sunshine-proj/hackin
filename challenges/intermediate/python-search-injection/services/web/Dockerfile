FROM python:3.12.16-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY --chmod=755 check-usage /usr/local/bin/check-usage
COPY app ./
CMD ["waitress-serve", "--listen=0.0.0.0:8080", "--threads=4", "app:app"]
