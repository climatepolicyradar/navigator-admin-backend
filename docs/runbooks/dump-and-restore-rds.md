# RDS: Dumping and Restoring

## Overview

How to dump a table or the whole navigator RDS database, and restore a dump
over an existing database or into a new one.

The examples dump production and restore into staging. Adapt them to the
environments you need.

## Connecting

Open a tunnel to the RDS through the bastion and set the `PG*` variables as in
[Step 1 of the flush connections runbook](flush-rds-connections.md#step-1-connect-to-the-database-via-bastion).
Every command below assumes that tunnel and those variables.

## Dumping

### Dumping a table

```bash
pg_dump --file "<file_path>" --table public.tablename $PGDATABASE
```

### Dumping a database

```bash
pg_dump -d $PGDATABASE -f ~/Documents/dumps/prod_dump_YYYY_MM_DD.sql
```

Be aware of:

- The schema will be owned by `navigator_admin`, so this user needs to exist in
  the destination database.
- This will also copy the `app_user` table, which will need its data deleting
  (see below).

## Restoring the database (overwriting)

1. Connect to the destination environment.
2. Stop anything that connects to the database, for example by scaling the
   admin backend's ECS service to zero tasks. Check with the query in
   [Step 2 of the flush connections runbook](flush-rds-connections.md#step-2-analyze-current-connections)
   that no connections are left.
3. Drop the entire database (you may want to back it up first):

   ```bash
   psql postgres
   drop database navigator;
   create database navigator;
   \q
   ```

4. Restore the sql dump (this needs to be done via psql, not pg_restore):

   ```bash
   psql -f prod_dump_YYYY_MM_DD.sql
   ```

5. Remove any environment specific data:

   ```bash
   psql
   delete from app_user;
   \q
   ```

6. Start whatever you stopped in step 2 again.

## Restoring the database (new)

1. Connect to the destination environment.
2. Create the new database (please follow the convention `navigator_YYYY_MM_DD`):

   ```bash
   psql postgres
   create database navigator_YYYY_MM_DD;
   \q
   ```

3. Update your env var:

   ```bash
   export PGDATABASE=navigator_YYYY_MM_DD
   ```

4. Restore the sql dump (this needs to be done via psql, not pg_restore):

   ```bash
   psql -f prod_dump_YYYY_MM_DD.sql
   ```

5. Ensure any environment specific data is either removed or corrected:

   ```bash
   psql
   delete from app_user;
   \q
   ```

6. Point the deployments at the new database: update `rds_database` in this
   repository's `infra` stack config, and anything else that reads the
   database name, then redeploy to complete the switch.
