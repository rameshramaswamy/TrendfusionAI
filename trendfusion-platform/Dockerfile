FROM python:3.11-slim

# Optimization: Prevent Python from writing pyc files to disc and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Optimization: Install system dependencies separately for caching
# netcat needed for checking DB readiness
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev netcat-openbsd \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Optimization: Create a non-root user 'appuser'
RUN addgroup --system appgroup && adduser --system --group appuser

COPY src/ ./src

# Change ownership to non-root user
RUN chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Optimization: Expose port explicitely
EXPOSE 8000

CMD ["gunicorn", "-c", "gunicorn_conf.py", "src.main:app"]