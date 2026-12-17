# Small official Python image
FROM python:3.12-slim

# All app files live in /app inside the container
WORKDIR /app

# Install dependencies first so Docker can reuse this step when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project
COPY . .

# Don't run as the root user (safer)
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# Start the menu app (use "docker run -it" so you can type)
CMD ["python", "app.py"]
