# Multi-stage build for Recommendation API
FROM python:3.11-slim as builder

WORKDIR /build

# Copy requirements
COPY requirements_api.txt .

# Install dependencies
RUN pip install --user --no-cache-dir -r requirements_api.txt


# Final stage
FROM python:3.11-slim

WORKDIR /app

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Copy application files
COPY recommendation_api.py .
COPY products_data.csv* .

# Set environment
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Run the API
CMD ["uvicorn", "recommendation_api:app", "--host", "0.0.0.0", "--port", "8000"]
