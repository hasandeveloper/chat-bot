# Production image — gunicorn manages multiple uvicorn worker processes,
# auto-sized to available CPU cores, with graceful restarts and structured
# access/error logging built in. See Dockerfile.dev for local development.
FROM tiangolo/uvicorn-gunicorn-fastapi:python3.10

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# No CMD here — the base image's own entrypoint (gunicorn + uvicorn workers)
# runs main.py's `app` object automatically (MODULE_NAME=main, VARIABLE_NAME=app
# are the image's defaults, and this project's layout already matches them).
