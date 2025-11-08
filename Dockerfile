FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Optional but helpful for wheels and health checks
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /code

# Install deps first for better layer caching
COPY requirements.txt /code/requirements.txt
RUN pip install --upgrade pip && pip install -r requirements.txt

# Now copy the rest
COPY . /code

# Default command is for the API container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
