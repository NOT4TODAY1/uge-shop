FROM python:3.14.4-slim@sha256:2ca02f32b4d9d893863367ce07ec1972819f476dd38d8612f2a9cb6a41cbb727

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN groupadd --system --gid 10001 appgroup \
    && useradd --system --uid 10001 \
       --gid appgroup --home-dir /app appuser

COPY requirements.lock .

RUN python -m pip install \
    --no-cache-dir \
    --require-hashes \
    -r requirements.lock

COPY app.py init_db.py docker-entrypoint.sh ./

RUN chmod 755 docker-entrypoint.sh \
    && chown -R appuser:appgroup /app

USER 10001:10001

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)"]

ENTRYPOINT ["./docker-entrypoint.sh"]

CMD ["gunicorn", "--bind=0.0.0.0:5000", "--workers=2", "--access-logfile=-", "--error-logfile=-", "app:app"]
