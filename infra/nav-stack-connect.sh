#!/bin/bash

###############################################################################
# See: infra/README.md
###############################################################################

set -euo pipefail

# Check if session-manager-plugin is installed
if ! command -v session-manager-plugin &>/dev/null; then
	echo "Error: session-manager-plugin is not installed or not in PATH"
	echo "Please install it and try again"
	echo "Follow https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html"
	exit 1
fi

if [[ -z ${AWS_PROFILE-} ]]; then
	PS3="No AWS_PROFILE set, type one here: "

	select aws_profile in staging prod production q; do
		case ${aws_profile} in
		"staging")
			AWS_PROFILE=${aws_profile}
			break
			;;
		"prod")
			AWS_PROFILE=${aws_profile}
			break
			;;
		"production")
			AWS_PROFILE=${aws_profile}
			break
			;;
		"q")
			exit
			;;
		*)
			echo "Ooops"
			;;
		esac
	done
fi
export AWS_PROFILE

case ${AWS_PROFILE} in
staging) ENVIRONMENT=staging ;;
prod | production) ENVIRONMENT=production ;;
*)
	echo "Error: AWS_PROFILE must be staging, prod or production"
	exit 1
	;;
esac

LOCAL_PORT=5434

param() {
	aws ssm get-parameter --region eu-west-1 --with-decryption \
		--name "/navigator-admin-backend/rds/$1" --query Parameter.Value --output text
}

echo
echo "🔨 Getting config for ${ENVIRONMENT}..."

# The bastion lives in the internal-tools repo (tools/bastion).
BASTION_TARGET=$(pulumi stack output bastion.id --stack "climatepolicyradar/bastion/${ENVIRONMENT}")
RDS_ADDRESS=$(param NAVIGATOR_ADMIN_DATABASE_ENDPOINT | cut -d: -f1)
DB_USER=$(param NAVIGATOR_ADMIN_DATABASE_USERNAME)
DB_PASS=$(param NAVIGATOR_ADMIN_DATABASE_PASSWORD)
RDS_DB=$(param NAVIGATOR_ADMIN_DATABASE_DB_NAME)

echo
echo "🔨 Building db connection string..."

# These values are exported so you can use a script in your current shell
VAR_FILE=~/.aws/${AWS_PROFILE}_vars.sh
{
	echo "export DATABASE_URL=postgresql://${DB_USER}:${DB_PASS}@localhost:${LOCAL_PORT}/${RDS_DB}"
	echo "export BACKEND_DATABASE_URL=postgresql://${DB_USER}:${DB_PASS}@localhost:${LOCAL_PORT}/${RDS_DB}"
	echo "export PGUSER=${DB_USER}"
	echo "export PGPASSWORD=${DB_PASS}"
	echo "export PGPORT=${LOCAL_PORT}"
	echo "export PGHOST=localhost"
	echo "export PGDATABASE=${RDS_DB}"
} >"${VAR_FILE}"
chmod 0600 "${VAR_FILE}"

echo
echo "🔨 Starting tunnel to ${RDS_ADDRESS}, using ${BASTION_TARGET}..."

PARAMETERS="{\"host\":[\"${RDS_ADDRESS}\"],\"portNumber\":[\"5432\"],\"localPortNumber\":[\"${LOCAL_PORT}\"]}"
TUNNEL="aws --profile ${AWS_PROFILE} --region eu-west-1 ssm start-session --target ${BASTION_TARGET} --document-name AWS-StartPortForwardingSessionToRemoteHost --parameters '${PARAMETERS}'"

OS=$(uname -s)
if [[ ${OS} == "Darwin" ]]; then
	# AppleScript string: escape the double quotes in the JSON parameters.
	osascript -e "tell app \"Terminal\" to do script \"${TUNNEL//\"/\\\"}\""
else
	gnome-terminal -- bash -c "${TUNNEL}"
fi

echo
echo "☑️  The tunnel is running in a new terminal: the database is on localhost:${LOCAL_PORT}"

echo
echo "⚠️  To use any scripts in this shell, please 'source ${VAR_FILE}'"
echo
