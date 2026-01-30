# Use Python 3.12 slim image as base
# "slim" means smaller size (~160MB instead of 900MB)
FROM python:3.12-slim

# Set working directory inside container
# Everything runs from this directory
WORKDIR /app

# Copy requirements.txt first (for better Docker caching)
# This layer is cached, so rebuilds are faster
COPY requirements.txt .

# Install Python dependencies
# --no-cache-dir reduces image size
RUN pip install --no-cache-dir -r requirements.txt

# Copy entire application code
# This is done after requirements to leverage Docker layer caching
COPY . .

# Expose port 8000 for FastAPI
# This documents that the app listens on port 8000
# (doesn't actually map the port - that's done at runtime)
EXPOSE 8000

# Set environment variable to ensure Python output is sent straight to logs
ENV PYTHONUNBUFFERED=1

# Health check - tells Docker how to verify the container is healthy
# Checks every 30 seconds, allows 3 failures before marking unhealthy
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Default command to run when container starts
# Runs the FastAPI server with uvicorn
CMD ["python", "-m", "uvicorn", "backend.04_fraud_detection_api:app", "--host", "0.0.0.0", "--port", "8000"]
