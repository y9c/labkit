# Use the official lightweight Python image.
# https://hub.docker.com/_/python
FROM python:3.11-slim

# Allow statements and log messages to immediately appear in the Knative logs
ENV PYTHONUNBUFFERED True

# Install system dependencies required for Poetry and health checks
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install system dependencies required for Poetry and health checks
RUN apt-get update && apt-get install -y --no-install-recommends curl

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Ensure Poetry and Python binaries are in PATH
ENV PATH="/root/.local/bin:$PATH"

# Set the working directory in the container
ENV APP_HOME /app
WORKDIR $APP_HOME

# Copy the local code to the container image.
COPY . ./

# Install project dependencies using Poetry
RUN poetry config virtualenvs.create false \
  && poetry install --no-dev --no-interaction --no-ansi

# Expose the port the app runs on
EXPOSE 8501

# Define healthcheck for Docker
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Set the entrypoint for the container
ENTRYPOINT ["streamlit", "run", "Home.py", "--server.port=8501", "--server.address=0.0.0.0"]
