# Use the official Python 3 base image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Copy the Python script into the container
COPY graphql-cop.py .

# Install dependencies
RUN pip install -r requirements.txt

# Set the entry point to the Python script so arguments can be passed
ENTRYPOINT ["python", "graphql-cop.py"]
