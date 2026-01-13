# Use official Python runtime as base image
FROM python:3.11-slim

WORKDIR /app

# Remove problematic Coral repo if exists
RUN rm -f /etc/apt/sources.list.d/coral-edgetpu.list

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    libpq-dev \
    ffmpeg \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

COPY .env .env

# Copy app code
COPY . .


EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
