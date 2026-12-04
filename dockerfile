# Start from an official Python image (slim = smaller size)
FROM python:3.13-slim 

# All commands run inside /app folder inside the container
WORKDIR /app

# Copy just the requirements file first
COPY requirements.txt .

# Install packages (this layer gets cached — rebuilds are fast)
RUN pip install -r requirements.txt

# Copy the rest of your code
COPY . .

# The command that runs when the container starts. --host 0.0.0.0 is required so the port is accessible from outside the container
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]