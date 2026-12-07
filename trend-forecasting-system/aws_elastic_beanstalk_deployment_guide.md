% Deploying app.py to AWS Elastic Beanstalk
% Trend Forecasting System
% October 10, 2026

> **Recommended path:** Deploy `app.py` as a Streamlit web process using an Elastic Beanstalk `Procfile`. Keep database and AWS credentials in Elastic Beanstalk environment properties, never in GitHub.

# What will be deployed

This guide deploys the Streamlit dashboard in `app.py`. The dashboard reads data from PostgreSQL through `db.py` and `config.py`. It does not train the model during startup; model training remains a separate operation run with `build_model_predictions.py`.

## Project files needed

- `app.py` — Streamlit entrypoint
- `db.py` and `config.py` — database connection code
- `requirements.txt` — Python dependencies
- `Procfile` — Elastic Beanstalk web-process command

# Before deploying

## Step 1 — Clean the local `.env` file

Remove the malformed lines reported by `python-dotenv`, including the unrelated text around lines 18 and 23. Every non-comment line must be a `KEY=VALUE` assignment.

```env
DB_HOST=your-database-host
DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_PORT=5432
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_DEFAULT_REGION=us-east-1
AWS_BUCKET_NAME=your-bucket
```

## Step 2 — Protect credentials

Confirm that `.env` is ignored by Git. Rotate the database password before making the repository public because `train_trend_model.py` contains a database password directly in its source code.

> **Security warning:** Do not commit `.env`, AWS access keys, database passwords, or `secrets.toml`. Prefer an Elastic Beanstalk instance role for S3 access instead of long-lived AWS access keys when possible.

## Step 3 — Test the dashboard locally

Run Streamlit from the project root. Do not run `python app.py`; that produces bare-mode warnings and does not start the normal Streamlit server.

```bash
streamlit run app.py
```

# Create the Elastic Beanstalk startup file

Create a file named exactly `Procfile`, with no file extension, in the repository root. It tells Elastic Beanstalk to keep Streamlit running and listen on the port assigned by AWS.

```text
web: streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true
```

# Deploy with the EB CLI

## Step 1 — Initialize the project

From the project directory, configure the AWS region and Python platform.

```bash
eb init
# Select your AWS region
# Select the Python platform
# Select a current Python version
```

## Step 2 — Create the environment

Create a single-instance environment for initial testing. You can add load balancing and autoscaling later.

```bash
eb create trend-forecasting-env
```

## Step 3 — Set environment variables

Use the Elastic Beanstalk console under **Environment → Configuration → Environment properties**, or set them with the CLI. Replace the placeholders with your actual values.

```bash
eb setenv DB_HOST=your-host DB_NAME=your-db DB_USER=your-user DB_PASSWORD=your-password DB_PORT=5432 AWS_DEFAULT_REGION=us-east-1 AWS_BUCKET_NAME=your-bucket
```

If the application needs AWS access keys, add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` through the console or a secure secrets workflow. Do not place them in the Procfile or source files.

## Step 4 — Deploy the source

Elastic Beanstalk installs packages from `requirements.txt` and starts the Procfile web process.

```bash
eb deploy
eb open
```

# Configure PostgreSQL access

The Elastic Beanstalk EC2 instance must be able to reach the PostgreSQL database. If the database is on Amazon RDS, update the RDS security group to allow TCP port 5432 from the Elastic Beanstalk instance security group. Keep `sslmode=require`, which is already configured in `config.py`.

> **Avoid:** Do not open PostgreSQL port 5432 to `0.0.0.0/0` unless it is a temporary, tightly controlled test. A security-group-to-security-group rule is safer.

# Common problems

| Symptom | Likely fix |
|---|---|
| Application failed to start | Check the Procfile spelling and confirm that `streamlit` is in `requirements.txt`. |
| Missing required environment variable | Add all `DB_*` and `AWS_*` values required by `Config.from_env()`. |
| Database connection refused | Check the database host, port 5432, SSL settings, and security-group rules. |
| `python-dotenv` parse warning | Remove unrelated text from `.env`; use comments beginning with `#` for notes. |
| 502 Bad Gateway | Review Elastic Beanstalk logs and confirm Streamlit is listening on `$PORT` and `0.0.0.0`. |

# Useful diagnostic commands

```bash
eb status
eb logs
eb health
eb open
```

# Deployment checklist

- [ ] `Procfile` exists in the repository root and starts with `web:`
- [ ] `requirements.txt` includes `streamlit` and `psycopg2-binary`
- [ ] `.env` is not committed to GitHub
- [ ] Elastic Beanstalk environment properties contain the required `DB_*` variables
- [ ] PostgreSQL security group allows the Elastic Beanstalk instance to connect on port 5432
- [ ] The dashboard works locally with `streamlit run app.py`
- [ ] Database credentials and the hardcoded password in `train_trend_model.py` have been rotated or removed

# Official references

- AWS Elastic Beanstalk Python platform: <https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-container.html>
- AWS Procfile configuration: <https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/python-configuration-procfile.html>
- Streamlit server options: <https://docs.streamlit.io/deploy/tutorials/docker>
