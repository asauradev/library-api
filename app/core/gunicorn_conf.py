import os

bind = "0.0.0.0:8000"

workers = int(os.getenv("WEB_CONCURRENCY", "2"))

worker_class = "uvicorn_worker.UvicornWorker"

timeout = int(os.getenv("GUNICORN_TIMEOUT", "60"))
graceful_timeout = int(os.getenv("GUNICORN_GRACEFUL_TIMEOUT", "30"))
keepalive = int(os.getenv("GUNICORN_KEEPALIVE", "5"))

accesslog = "-"
errorlog = "-"
loglevel = os.getenv("LOG_LEVEL", "info")

capture_output = True
