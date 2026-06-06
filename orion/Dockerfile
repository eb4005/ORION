FROM python:3.12-slim

WORKDIR /app

# Install system deps for PDF processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpoppler-cpp-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default: run the pipeline on a mounted submission
ENTRYPOINT ["python", "main.py"]
CMD ["run", "--submission", "/data/submission.json", "--storage-path", "/data", "--output", "/output"]
