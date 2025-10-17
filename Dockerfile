FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directory for generated code
RUN mkdir -p app/generated_code

# Expose port
EXPOSE 7860

# Run the application
CMD ["uvicorn", "app.server:app", "--host", "0.0.0.0", "--port", "7860"]