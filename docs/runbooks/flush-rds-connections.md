# RDS Connection Alarm Runbook: Flushing Idle Connections

## Overview

This runbook provides instructions for handling RDS connection alarms,
by identifying and terminating idle database connections that are
preventing proper resource management.

## When to Use This Runbook

Use this runbook when:

- RDS connection alarm has been triggered
- Database connection count is approaching or has exceeded limits
- Applications are experiencing connection timeouts
- Database performance is degraded due to connection exhaustion

## Prerequisites

- AWS credentials for the environment
- The `session-manager-plugin`
- PostgreSQL client installed

## Connection Setup

### Step 1: Connect to the Database via Bastion

The bastion lives in the internal-tools repo, in
[`tools/bastion`](https://github.com/climatepolicyradar/internal-tools/tree/main/tools/bastion).
It is SSM-only. The infra in this repo adds the security group rules that let it
reach the RDS on 5432.

Open a port forward from local port 5433 to the RDS, through the bastion. Run
this in its own terminal and leave it running:

```bash
# Where ENVIRONMENT is staging or production
export AWS_PROFILE=${ENVIRONMENT}

BASTION=$(pulumi stack output bastion.id --stack climatepolicyradar/bastion/${ENVIRONMENT})
RDS_HOST=$(aws ssm get-parameter --with-decryption \
  --name /navigator-admin-backend/rds/NAVIGATOR_ADMIN_DATABASE_ENDPOINT \
  --query Parameter.Value --output text | cut -d: -f1)

aws ssm start-session --region eu-west-1 --target "${BASTION}" \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters "{\"host\":[\"${RDS_HOST}\"],\"portNumber\":[\"5432\"],\"localPortNumber\":[\"5433\"]}"
```

In a new terminal, connect with the credentials from Parameter Store:

```bash
param() {
  aws ssm get-parameter --with-decryption --name "/navigator-admin-backend/rds/$1" \
    --query Parameter.Value --output text
}

export PGHOST=localhost PGPORT=5433
export PGUSER=$(param NAVIGATOR_ADMIN_DATABASE_USERNAME)
export PGPASSWORD=$(param NAVIGATOR_ADMIN_DATABASE_PASSWORD)
export PGDATABASE=$(param NAVIGATOR_ADMIN_DATABASE_DB_NAME)
psql
```

## Diagnosis Steps

### Step 2: Analyze Current Connections

Once connected to the PostgreSQL database,
run the following query to view all active connections grouped by their status:

```sql
SELECT
  datname AS database,
  usename AS username,
  application_name,
  client_addr,
  state,
  count(*) AS connection_count
FROM
  pg_stat_activity
GROUP BY
  datname, usename, application_name, client_addr, state
ORDER BY
  connection_count DESC;
```

### Step 3: Interpret the Results

Look for concerning patterns in the output:

- **`idle in transaction`** - These are the most problematic as they:
  - Hold locks that block other operations
  - Prevent PostgreSQL from performing garbage collection
  - Indicate uncommitted/unrolled back transactions
- **`idle`** - Less critical but still consuming connection slots
- **`active`** - Currently executing queries (generally normal)

Example output showing a problem state:

```markdown
database | username | application_name | client_addr | state | connection_count
-----------+-----------------+------------------------+--------------+---------------------+------------------
navigator | navigator_admin | | 10.0.137.94 | idle in transaction | 36
navigator | navigator_admin | | 10.0.161.224 | idle in transaction | 31
navigator | navigator_admin | | 10.0.139.147 | idle | 7
```

In this example, 67 "idle in transaction" connections indicate a serious issue.

## Resolution Steps

### Step 4: Terminate Idle Connections

If you identify a high number of problematic connections, terminate them using:

#### For "idle in transaction" connections (most critical)

```sql
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle in transaction';
```

#### For all idle connections (use with caution)

```sql
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state IN ('idle', 'idle in transaction');
```

### Step 5: Verify Resolution

Re-run the connection analysis query from Step 2 to confirm connections
have been terminated and the count has decreased.

## Post-Resolution Actions

### Step 6: Identify Root Cause

1. **Identify Source IPs**
   Note the `client_addr` values from the problematic connections
2. **Map IPs to Services**
   Determine which applications/services these IPs belong to
3. **Review Application Logs**
   Check for transaction handling issues in the identified services

### Step 7: Preventive Measures

Document findings and consider:

- Reviewing application connection pooling settings
- Implementing connection timeouts
- Adding transaction timeout configurations
- Monitoring for uncommitted transactions

To identify which service is spawning connections, identify the IP address
source of the 'idle' or 'idle in transaction' connections from RDS
(via the query in Step 3).

Then run `aws ec2 describe-network-interfaces --filters "Name=addresses.private-ip-address,Values=IP_ADDRESS_FROM_RDS"`
to identify what interfaces in AWS use that IP.

Typically the security group will be named relevant to the service, e.g.:

```bash
aws ec2 describe-network-interfaces --filters "Name=addresses.private-ip-address,Values=10.0.155.110" --profile prod
```

```json
{
    "NetworkInterfaces": [
        {
            "Attachment": {
                "AttachTime": "2025-08-04T09:41:27+00:00",
                "AttachmentId": "eni-attach-0e55a528249bbfada",
                "DeleteOnTermination": false,
                "DeviceIndex": 2,
                "NetworkCardIndex": 0,
                "InstanceOwnerId": "323226177487",
                "Status": "attached"
            },
            "AvailabilityZone": "eu-west-1b",
            "Description": "6c6d84ff27e7447eb2f8bd304413ea82",
            "Groups": [
                {
                    "GroupId": "sg-004a8d10280959143",
                    "GroupName": "**NavigatorProd-admin-backend-security-group**"
                }
            ],
...
```

## Important Notes

⚠️ **Caution**: Terminating connections will abort any in-progress transactions.
Ensure you understand the impact before executing termination commands.

⚠️ **Root Cause**: Simply terminating connections treats the symptom, not the cause.
Always investigate why connections are being left in an idle state.

## Monitoring

After resolution, monitor:

- RDS connection metrics in CloudWatch
- Application error logs for connection failures
- Database performance metrics

## Escalation

If the issue persists or recurs frequently:

1. Investigate application code for transaction management issues
2. Review connection pooling configurations
3. Consider increasing RDS connection limits if appropriate
4. Escalate to the database team for further analysis

---

**Last Updated**: 2025-08-04  
**Maintained By**: Application Team
