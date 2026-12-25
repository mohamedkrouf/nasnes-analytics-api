# NasNes Analytics API

A containerized web analytics API that records page visit events and aggregates them over time, built with **FastAPI**, **SQLModel** and **TimescaleDB**.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![TimescaleDB](https://img.shields.io/badge/TimescaleDB-PostgreSQL%2017-FDB515)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

## Overview

Clients send one event per page visit (page, user agent, referrer, session, duration). Events are stored in a TimescaleDB **hypertable**, and the API returns visit counts and average duration per time bucket, page and operating system.

## Highlights

- **Time-series storage:** a hypertable partitioned into 1-day chunks, with a 3-day retention policy.
- **Server-side aggregation:** `time_bucket` queries with configurable bucket width and page filtering.
- **User agent classification:** operating system derived in SQL with a `CASE` expression.
- **Typed API:** request and response validation with SQLModel, plus interactive OpenAPI docs.
- **Containerized stack:** API, database and Grafana run together with Docker Compose.
- **Environment-based configuration:** connection settings are read from environment variables.

## Tech stack

| Layer | Technology |
|---|---|
| API | FastAPI, Uvicorn, Gunicorn |
| Models and ORM | SQLModel, SQLAlchemy, Psycopg 3 |
| Database | TimescaleDB on PostgreSQL 17 |
| Visualization | Grafana OSS |
| Tooling | Docker, Docker Compose, python-decouple, Jupyter |

## Architecture

```mermaid
flowchart LR
    client["Clients and notebooks"]
    grafana_user["Analyst"]

    subgraph compose["Docker Compose network"]
        api["app<br/>FastAPI :8002"]
        db[("db_service<br/>TimescaleDB :5432")]
        grafana["grafana<br/>:3000"]
    end

    client -- "HTTP / JSON" --> api
    api -- "SQL via Psycopg" --> db
    grafana_user -- "Browser" --> grafana
    grafana -- "SQL data source" --> db
    db --- volume[("timescaledb_data<br/>volume")]
    grafana --- gvolume[("grafana_data<br/>volume")]
```

## Request flow

```mermaid
sequenceDiagram
    autonumber
    participant C as Client
    participant A as FastAPI
    participant D as TimescaleDB

    Note over A,D: Startup creates tables, hypertable and retention policy

    C->>A: POST /api/events/
    A->>A: Validate payload
    A->>D: INSERT event
    D-->>A: Stored row with id and time
    A-->>C: Event

    C->>A: GET /api/events/?duration=1 day
    A->>D: time_bucket with GROUP BY bucket, OS, page
    D-->>A: Aggregated rows
    A-->>C: Counts and average duration
```

## Data model

```mermaid
erDiagram
    EVENTMODEL {
        int id PK "auto increment"
        timestamptz time PK "UTC, partition column"
        string page "indexed"
        string user_agent "indexed"
        string ip_address "indexed"
        string referrer "indexed"
        string session_id "indexed"
        int duration "defaults to 0"
    }
```

### Hypertable lifecycle

```mermaid
flowchart LR
    event["New event"] --> hypertable["eventmodel hypertable"]
    hypertable --> today["Chunk: current day"]
    hypertable --> recent["Chunks: recent days"]
    hypertable --> old["Chunks older than 3 days"]
    old --> drop["Dropped by retention policy"]
```

## API reference

| Method | Path | Description |
|---|---|---|
| `GET` | `/healthz` | Health check |
| `POST` | `/api/events/` | Record a page visit |
| `GET` | `/api/events/` | Aggregated statistics |
| `GET` | `/api/events/{event_id}` | Fetch a single event |

**Record an event**

```bash
curl -X POST http://localhost:8002/api/events/ \
  -H "Content-Type: application/json" \
  -d '{"page": "/pricing", "session_id": "abc123", "duration": 42}'
```

**Query statistics**

```bash
curl "http://localhost:8002/api/events/?duration=1%20day&pages=/pricing&pages=/about"
```

| Query parameter | Default | Meaning |
|---|---|---|
| `duration` | `1 day` | Width of each time bucket |
| `pages` | Common site paths such as `/`, `/about`, `/pricing` | Pages to include, repeatable |

Each result row includes `bucket`, `operating_system`, `page`, `avg_duration` and `count`.

## Getting started

**Requirements:** Docker with Docker Compose.

1. Clone the repository.

   ```bash
   git clone https://github.com/mohamedkrouf/nasnes-analytics-api.git
   cd nasnes-analytics-api
   ```

2. Create `.env.compose` in the project root.

   ```env
   DATABASE_URL=postgresql+psycopg://time-user:time-pw@db_service:5432/timescaledb
   DB_TIMEZONE=UTC
   ```

3. Start the stack.

   ```bash
   docker compose up --build
   ```

4. Open the services.

   - API docs: <http://localhost:8002/docs>
   - Grafana: <http://localhost:3000> (`admin` / `admin123`). Add a PostgreSQL data source with host `db_service:5432`.

If the API starts before the database is ready, run `docker compose restart app`.

> The credentials in this repository are for local development only. Replace them before any shared or public deployment.

## Sample data

`nbs/4-send-data-to-the-api.ipynb` includes a cell that uses Faker to send 10,000 synthetic events to the running API.

## Project structure

```text
.
├── boot/docker-run.sh      # Gunicorn startup script
├── nbs/                    # Exploration and API testing notebooks
├── src/
│   ├── main.py             # App setup, CORS, health check
│   └── api/
│       ├── db/             # Configuration, engine, sessions
│       └── events/         # Models and routes
├── compose.yaml            # API, TimescaleDB, Grafana
├── Dockerfile
└── requirements.txt
```

## Deployment notes

The Docker image runs Gunicorn with Uvicorn workers, reads `PORT` from the environment and exposes `/healthz`. The project is not currently deployed.

The database needs TimescaleDB features under the Timescale license. Managed PostgreSQL offering only the Apache edition rejects the retention policy at startup.

## Limitations and roadmap

- [ ] Add authentication and rate limiting
- [ ] Restrict CORS to trusted origins
- [ ] Anonymize or drop IP addresses
- [ ] Add automated tests and CI
- [ ] Add database migrations
- [ ] Add a Compose health check for database readiness

## Acknowledgements

Built while following CodingEntrepreneurs' *FastAPI Python Tutorial: Build an Analytics API from Scratch*.