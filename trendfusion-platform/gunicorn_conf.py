import multiprocessing
import os

# Number of workers: (2 x CPUs) + 1 is the standard formula
workers_per_core = 2
cores = multiprocessing.cpu_count()
default_web_concurrency = workers_per_core * cores + 1
web_concurrency = os.getenv("WEB_CONCURRENCY", default_web_concurrency)

# Configuration
bind = "0.0.0.0:8000"
workers = int(web_concurrency)
worker_class = "uvicorn.workers.UvicornWorker"

# Reliability
keepalive = 120
timeout = 120
graceful_timeout = 120

# Logging
loglevel = "info"
errorlog = "-"  # Stdout
accesslog = "-" # Stdout