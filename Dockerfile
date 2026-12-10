FROM python:3.13-slim

WORKDIR /usr/src
ENV PYTHONPATH=/usr/src

# git: for downloading the db-client in the pyproject.toml
# Install PostgreSQL client tools
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    git \
    python3-dev \
    postgresql-client && \
    rm -rf /var/lib/apt/lists/*

# Requirements
# Taken from https://docs.astral.sh/uv/guides/integration/docker/#installing-uv
COPY --from=ghcr.io/astral-sh/uv:0.11.16 /uv /uvx /bin/
# This ensures that the dependencies are installed at system python level
# without having to activate a venv
ENV UV_PROJECT_ENVIRONMENT="/usr/local/" \
    UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1
COPY uv.lock pyproject.toml ./
RUN uv sync --locked --no-install-project

# Now code
COPY ./app ./app
COPY ./tests ./tests
# required for telemetry metrics
COPY service-manifest.json .

EXPOSE 8888

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8888"]
