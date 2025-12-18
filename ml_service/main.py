import time
import random
from fastapi import FastAPI, Response
from prometheus_client import Histogram, Counter, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI()

# Метрика латентности (то, что нужно для p95)
REQUEST_LATENCY = Histogram(
    "request_latency_seconds",
    "Request latency in seconds",
    buckets=(0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0)
)

REQUEST_ERRORS = Counter("request_errors_total", "Total number of request errors")


@app.get("/predict")
def predict(delay_s: float = 0.0, fail: bool = False):
    """
    delay_s — искусственная задержка (для проверки алерта)
    fail — искусственная ошибка
    """
    start = time.time()
    try:
        if delay_s > 0:
            time.sleep(delay_s)
        else:
            # небольшой реалистичный шум, чтобы график не был идеально ровным
            time.sleep(random.uniform(0.02, 0.15))

        if fail:
            raise RuntimeError("Simulated failure")

        return {"ok": True, "delay_s": delay_s}
    except Exception:
        REQUEST_ERRORS.inc()
        return Response(content='{"ok":false}', media_type="application/json", status_code=500)
    finally:
        REQUEST_LATENCY.observe(time.time() - start)


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
