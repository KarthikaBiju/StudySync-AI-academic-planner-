# StudySync AI Production Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency files
COPY backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy application source
COPY algorithms/ algorithms/
COPY backend/ backend/

# Set working directory to backend
WORKDIR /app/backend

# Environment settings
ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production
ENV PORT=5000

EXPOSE 5000

# Run with Gunicorn WSGI server
CMD exec gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120 "app:create_app()"
