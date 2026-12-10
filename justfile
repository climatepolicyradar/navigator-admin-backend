# list all available recipes
default:
    @just --list

# --- Setup --- #

# install dependencies
install +OPTS="":
    uv sync {{ OPTS }}

# set up the project: check global dependencies, install, and install the git hooks
setup: check-dependencies install
    trunk git-hooks sync

# check the global dependencies are installed (keep in step with the README's "Global dependencies" list)
check-dependencies:
    #!/usr/bin/env bash
    set -euo pipefail
    for dep in trunk uv aws docker; do
        if ! command -v "${dep}" >/dev/null 2>&1; then
            echo "${dep} is not installed. See readme for links to instructions."
            exit 1
        fi
    done

# --- Dev --- #

# run the app and its dependencies locally, on http://localhost:8888
dev: dev-rds-dump
    docker compose -f docker-compose-dev.yml up --build

# download the staging database dump, unless there already is one
dev-rds-dump:
    [ ! -f ./dumps/navigator.sql ] && aws --profile staging s3 cp s3://cpr-staging-rds/dumps/navigator.sql ./dumps/ || echo 0

# download the latest staging database dump: should only be needed after significant schema changes
dev-rds-dump-update:
    aws --profile staging s3 cp s3://cpr-staging-rds/dumps/navigator.sql ./dumps/navigator.sql

# --- Test --- #

# run the unit and integration tests
test: test-unit test-integration

# run the unit tests, without docker, e.g. `just test-unit tests/unit_tests -k bulk_import`
test-unit +OPTS="tests/unit_tests/":
    uv run pytest --disable-warnings -vvv {{ OPTS }}

# run the integration tests in docker, e.g. `just test-integration tests/integration_tests -k update`
test-integration +OPTS="tests/integration_tests":
    TEST="{{ OPTS }}" docker compose -f docker-compose-test.yml run --rm webapp

# --- Build --- #

# build the production image
build:
    docker build --tag navigator-admin-backend .

# build the images for docker-compose.yml
build-dev:
    docker compose build

# --- Run --- #

# run the app from the production image, with a local database, S3 and pgAdmin
run:
    docker compose -f docker-compose.yml up -d --remove-orphans

# build and run the app from the production image
start: build-dev run

# --- Clean --- #

# stop the dev and test stacks and delete the database dump
clean:
    docker compose -f docker-compose-dev.yml down
    docker compose -f docker-compose-test.yml down
    rm ./dumps/navigator.sql
