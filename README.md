# navigator-admin-backend

Backend for the Admin webapp

## Getting started

### Global dependencies

These are global tools and libraries that are required to run the backend:

<!-- trunk-ignore(markdownlint/MD013) -->
<!-- please update this list in the justfile check-dependencies recipe if you add others -->

- [just](https://just.systems/man/en/packages.html)
- [trunk](https://docs.trunk.io/cli/install#using-curl)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [awscli](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [docker](https://docs.docker.com/desktop/)

If you have not set up the project previously run:

```shell
    just setup
```

Run `just` on its own to list all the available recipes.

### Development

To get a running version of the API on
[http://localhost:8888](http://localhost:8888) run:

```shell
    just dev
```

To run the full test suite run:

```shell
    just test
```

To run unit tests without Docker run:

```shell
    just test-unit

    # a specific file
    just test-unit tests/unit_tests/routers/bulk_import/test_bulk_import.py

    # a specific function / expression
    just test-unit tests/unit_tests/routers/bulk_import/test_bulk_import.py -k when_not_authenticated
```

To run integration tests (Docker) run:

```shell
    just test-integration

    # a specific suite/file
    just test-integration tests/integration_tests/collection

    # a specific function / expression
    just test-integration tests/integration_tests/collection/test_update.py -k when_not_authorised
```

## Background

This repository along with the [frontend repository](https://github.com/climatepolicyradar/navigator-admin-frontend)
forms the necessary components that make up the Admin Pages/Interface/Service.
These pages will provide the ability to edit Documents, Families, Collections
and Events (DFCE).
At the moment an MVP is being worked on that will have limited functionality,
the specification can be found on the CPR notion pages here:
[MVP Admin Interface](https://www.notion.so/climatepolicyradar/MVP-Admin-Interface-bf253a7ab30b4779a846d4322ca4c3f3).
Also on the notion pages is the [Admin API Specification](https://www.notion.so/climatepolicyradar/Admin-API-Specification-2adecc8411324b8181e05184fc6a5431#8da09a31c3f244e6a5acfacc9dfd9e2f).

## Issues / Progress

See [the linear project](https://linear.app/climate-policy-radar/project/admin-interface-2fbc66adc34c).

## Developers

If you are new to the repository, please ensure you read the [getting starting guide](GETTING_STARTED.md)
and the [design guide](DESIGN.md).

## Bulk Import

For the full procedure on how to do a bulk import of data see this [document](https://github.com/climatepolicyradar/bulk-import/blob/main/STANDARD_BULK_IMPORT_PROCEDURE.md).
