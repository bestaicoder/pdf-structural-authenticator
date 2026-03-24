# Use official lightweight Python image
FROM python:3.11-slim

# Set working directory
WORKDIR /code

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the core app directory
COPY ./app /code/app

# Railway provides the PORT environment variable dynamically
ENV PORT=8000
EXPOSE $PORT

# Command to run the application
CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT
