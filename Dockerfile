# Builder stage
FROM python:3.11-slim as builder

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libjpeg-dev \
    libgif-dev \
    librsvg2-dev \
    libxml2-dev \
    libxslt1-dev \
    libpng-dev \
    libwebp-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir gunicorn

# Set working directory
WORKDIR /app

# Create required directories
RUN mkdir -p /app/static /app/staticfiles

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --retries 5 --timeout 60

# Copy application code
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Production stage
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libcairo2 \
    libpango-1.0-0 \
    libjpeg62-turbo \
    libgif7 \
    librsvg2-2 \
    libxml2 \
    libxslt1.1 \
    libpng16-16 \
    libwebp7 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir gunicorn

# Set working directory
WORKDIR /app

# Create required directories
RUN mkdir -p /app/static /app/staticfiles

# Copy dependencies and static files from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /app /app
COPY --from=builder /app/staticfiles /app/staticfiles

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DJANGO_SETTINGS_MODULE=khalm_data_system.settings

# Expose port 8000
EXPOSE 8000

# Command to run the application
CMD ["gunicorn", "khalm_data_system.wsgi:application", "--bind", "0.0.0.0:8000", "--timeout", "300"]