# Educational Platform

A web application where students can browse courses, enroll, and study lessons. Administrators organize courses by grade, build units and lessons, and upload learning materials.

> **Work in progress**  
> I’m still actively developing this project. Features, APIs, and setup instructions may change as I continue working on it.

## How it works

- **Web application** — Nginx forwards requests to FastAPI, which serves HTML pages and API endpoints.
- **Data storage** — PostgreSQL stores platform data. SQLAlchemy handles database access and Alembic manages schema migrations.
- **Background jobs** — Celery workers run tasks, Celery Beat schedules them, and Redis serves as the message broker and result store.
- **Search** — Debezium captures changes in PostgreSQL and publishes them to Kafka. A Python consumer updates Elasticsearch, and Kibana lets you inspect the indexed data.

## Run locally

Install Git and Docker with Docker Compose v2. The optional search setup also requires Python 3 on your machine.

### 1. Clone the repository

```bash
git clone https://github.com/amanfaisal03/educational-platform-.git
cd educational-platform-
```

### 2. Configure the application

Create a file named `.env` in the project root. Replace both placeholders with private values. You can generate a signing key with `openssl rand -hex 32`.

```dotenv
SECRET_KEY=replace_with_a_random_signing_key
ADMIN_NAME=Admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=replace_with_a_unique_password
ELASTICSEARCH_URL=http://elasticsearch:9200
```

Keep `.env` out of Git. Docker Compose supplies the database and Redis connection URLs.

### 3. Start the services

```bash
docker compose up -d --build
docker compose logs -f backend
```

The backend runs Alembic migrations before starting FastAPI. Once you see `Application startup complete`, press Ctrl+C to leave the log view. The services will keep running.

### 4. Create the administrator account

```bash
docker compose exec backend python -c "import apis.main; from modules.users.admin.admin_seed import create_admin; create_admin()"
```

Open [the sign-in page](http://localhost:8081/) and use the admin email and password from `.env`. You can also [register a student account](http://localhost:8081/api/v1/auth/sign_up) or explore the [interactive API documentation](http://localhost:8081/docs).

## Enable search indexing

Compose starts the search services. To connect them to the database, complete these steps after the migrations finish and Kafka Connect is ready.

```bash
docker compose cp debezium/setup.sql postgres:/tmp/setup.sql
docker compose exec postgres psql -U platform_user -d platformdb -f /tmp/setup.sql
python3 debezium/register.py
```

The SQL script prompts you to set a password for the PostgreSQL role `debezium`. Enter that same password when the Python script asks for it.

Check the [connector status](http://localhost:8083/connectors/educational-postgres-connector/status). Both the connector and its task should report `RUNNING`. You can inspect the indexed data in [Kibana](http://localhost:5601/).

## Stop the application

```bash
docker compose down
```

Docker keeps the named volumes so your local data is available the next time you start the services.

> **Local development only**  
> The Compose configuration uses default database credentials, disables Elasticsearch security, and allows cookies over HTTP. Review these settings before deploying to a public server.
