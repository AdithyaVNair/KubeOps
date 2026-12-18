FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    APP_VERSION=1.0.0

WORKDIR /app
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY app.py /app/app.py
USER appuser

EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --retries=3 CMD wget -qO- http://127.0.0.1:8080/healthz || exit 1

CMD ["python", "/app/app.py"]
