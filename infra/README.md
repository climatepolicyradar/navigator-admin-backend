# Admin Backend API server

---

## Usage

To perform an initial deployment, run the following commands to setup the
developer environment:

            python3 -m venv venv
            venv\Scripts\activate
            pip3 install -r requirements.txt

To check whether this has been successful run the following command:

            pulumi preview

## Connecting to the RDS

`nav-stack-connect.sh` connects your local machine to the navigator RDS in
staging or production, through the bastion in the internal-tools repo
([`tools/bastion`](https://github.com/climatepolicyradar/internal-tools/tree/main/tools/bastion)).

You need the `session-manager-plugin`, `pulumi` logged in, and AWS credentials
for the environment. Set `AWS_PROFILE` to `staging`, `prod` or `production`:

    AWS_PROFILE=staging ./nav-stack-connect.sh

The script opens a new terminal (Terminal on a Mac, `gnome-terminal` on Linux)
running a port forward from `localhost:5434` to the RDS. Leave it running for as
long as you need the database.

To set the database environment variables in your shell, source the file the
script writes:

    source ~/.aws/${AWS_PROFILE}_vars.sh
