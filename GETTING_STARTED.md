# Getting Started

## Environment

It is assumed that you have installed [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
to manage your python environments locally.

The make command below checks your global dependencies and uses `uv` to create a
virtualenv in `.venv` with all dependencies installed:

```shell
just setup
```

Create a `.env` file, you can use the example one running:

```shell
cp .env.example .env
```

**NOTE**: When running the app in docker, different values are required for some
environment variables (as per comments in .env.example). So, if running the app
or tests without docker, create a separate .env file (e.g. .env.local) with the
correct values for local development.

This can then be activated in any shell with `source .venv/bin/activate`, or you
can prefix commands with `uv run` instead.

Also ensure that you have the git commit hooks installed to maintain code
quality:

```shell
make git_hooks
```

## Running locally

With your environment correctly setup (see previous section), you can now run
the admin backend locally using:

```shell
python app/main.py
```

**NOTE** if you get the error: `ModuleNotFoundError: No module named 'app'` you
may need to add you current working directory to `PYTHONPATH`. You can do this
by running `export PYTHONPATH=.` in the root folder of the repo.

This should run the app [locally on port 8888](http://0.0.0.0:8888) and the json
logging should appear in the console.

## Building

This backend component is tested and deployed as a docker container. This
container can be built and used locally with:

```shell
just build
```

This should generate a container image named `navigator-admin-backend`. To build
and run a Docker container based on this image, you can run the following
command locally:

```shell
just start
```

## Testing

### Unit Tests

These tests are designed not to require a database and therefore run quickly.
These can be run locally with `pytest -vvv unit_tests` or from within the
container using `just test-unit`. The second approach is preferred as this is
how the tests run in the Github Actions CI pipeline.

### Integration Tests

These tests are designed to require a database as well as an AWS S3 mock service
provided by [moto](https://docs.getmoto.org/en/latest/docs/server_mode.html) in
server mode, and therefore will pull and run Postgres and moto containers.
These can be run locally with `pytest -vvv integration_tests` - however this will
require that you have spun up local postgres and moto instances.

The S3 stand-in is exposed on `http://localhost:4566`, so to point the app or tests
at it from outside docker set `AWS_ENDPOINT_URL=http://localhost:4566` (any
`AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` will do). Buckets are created on
start-up by `tests/integration_tests/init-s3.py`, and are lost when the container
stops.

The S3 stand-in is exposed on `http://localhost:4566`, so to point the app or tests
at it from outside docker set `AWS_ENDPOINT_URL=http://localhost:4566` (any
`AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` will do). Buckets are created on
start-up by `tests/integration_tests/init-s3.py`, and are lost when the container
stops.

The preferred way it to use `just test-integration` as this is will build and
start up all the required services and is how the tests run in the Github Actions
CI pipeline.

## Deploying

Currently the deployment is manual, this required the following steps:

- Create a new tagged release [here](https://github.com/climatepolicyradar/navigator-admin-backend/releases)
- Wait for the `semver` Action to run in github - this creates and pushes the
  image into ECR
- Log into the AWS console in the environment you wish to deploy.
- In AppRunner - find the running images and hit the `Deploy` button.

## Finally

Before reading or writing any code or submitting a PR, please read [the design guide](DESIGN.md)
