# BioAgent Docker Image
FROM python:3.11-slim

LABEL maintainer="BioAgent Team"
LABEL description="BioAgent - AI Research Agent for Bioinformatics"

WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    libssl-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/data /app/logs /app/output /app/ssl

# Create non-root user for security
RUN useradd -m -u 1000 bioagent && \
    chown -R bioagent:bioagent /app
USER bioagent

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start command
CMD ["uvicorn", "src.bioagent.sync.api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
