# Use Python as the base image.
FROM python:3.14-slim

# Set the working directory inside the container.
WORKDIR /app

# Prevent Python from creating unnecessary cache files.
ENV PYTHONDONTWRITEBYTECODE=1

# Display Python logs immediately.
ENV PYTHONUNBUFFERED=1

# Install dependencies first for better build caching.
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code.
COPY app/ ./app/

# FastAPI listens on port 8000.
EXPOSE 8000

# Start the production API server.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
