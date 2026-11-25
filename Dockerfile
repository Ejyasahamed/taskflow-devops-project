# TechNova Task Manager - Dockerfile
# Beginner-friendly, production-ready Python container

FROM python:3.11-slim

# Avoid buffering stdout/stderr
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=5000 \
    DATABASE_PATH=/app/data/tasks.db

WORKDIR /app

# Create directory for persistent SQLite database
RUN mkdir -p /app/data

# Install Python dependencies first for caching efficiency
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Expose web service port
EXPOSE 5000

# Health check to ensure Flask application is responding
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Launch the application
CMD ["python", "app.py"]
