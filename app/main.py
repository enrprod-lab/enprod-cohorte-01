import os
import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="EnProd Status API")

REQUEST_COUNT = Counter(
    "enprod_requests_total",
    "Nombre total de requêtes HTTP",
    ["endpoint", "status"],
)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "enprod")
DB_USER = os.getenv("DB_USER", "enprod_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "changeme")


def check_db() -> bool:
    """Vérifie la connexion PostgreSQL."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            connect_timeout=2,
        )
        conn.close()
        return True
    except Exception:
        return False


@app.get("/")
def read_root():
    REQUEST_COUNT.labels(endpoint="/", status="200").inc()
    return {
        "service": "enprod-status-api",
        "env": os.getenv("APP_ENV", "dev"),
        "version": os.getenv("APP_VERSION", "1.0.0"),
        "status": "running",
    }


@app.get("/health")
def healthcheck():
    """Endpoint utilisé par Nginx, Docker Compose et les probes Kubernetes."""
    db_ok = check_db()
    if os.getenv("REQUIRE_DB", "false").lower() == "true" and not db_ok:
        REQUEST_COUNT.labels(endpoint="/health", status="503").inc()
        raise HTTPException(status_code=503, detail="Database unreachable")

    REQUEST_COUNT.labels(endpoint="/health", status="200").inc()
    return {
        "status": "ok",
        "database": "connected" if db_ok else "not_checked_or_down",
    }


@app.get("/metrics")
def metrics():
    """Endpoint scrapé par Prometheus en Semaine 4."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
