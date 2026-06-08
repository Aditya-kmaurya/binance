# Use official Python 3.12 slim image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Install system dependencies (build-essential helps compile any C dependencies if needed)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy bot application and CLI files
COPY bot/ ./bot/
COPY cli.py .

# Create logs directory inside the container
RUN mkdir -p logs

# Configure entrypoint to call python cli.py
ENTRYPOINT ["python", "cli.py"]

# Default command displays the CLI help menu
CMD ["--help"]
