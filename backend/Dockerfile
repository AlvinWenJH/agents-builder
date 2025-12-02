# Use uv Python 3.12 image for modern package management
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Install docker.io
RUN apt-get update && \
    apt-get install -y docker.io ca-certificates && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set environment variables
ENV CONTAINER_HOME=/app

# Set work directory
WORKDIR $CONTAINER_HOME

# Copy dependency files for better caching
COPY pyproject.toml uv.lock ./

# Install dependencies using uv with cache mount
RUN --mount=type=cache,target=/tmp/uv-cache \
    uv sync --frozen --no-dev

# Copy application code
COPY api ./api

COPY core ./core

COPY services ./services

# Expose port
EXPOSE 8000
