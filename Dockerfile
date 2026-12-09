# ITS Flow - production image
# Uses the small official Python image and runs the app with gunicorn,
# a production web server (flask run is only for development).
FROM python:3.11-slim

# Don't write .pyc files and show Python output straight away in the logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install the packages first so Docker can reuse this layer when only the code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app (files in .dockerignore are left out)
COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "itsflow:app"]
