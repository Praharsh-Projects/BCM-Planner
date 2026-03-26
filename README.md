# BCM Planner

BCM Planner is a web-based Business Continuity Management tool built with FastAPI, React, and PostgreSQL-ready persistence. It models critical assets and dependencies, performs Business Impact Analysis, captures resilience exercise logs, and generates exportable PDF recovery plans aligned to ISO 22301 workflows.

## Architecture

```mermaid
flowchart TD
  A[Asset Registry] --> B[Dependency Mapping]
  B --> C[BIA Assessment]
  C --> D[Disruption Impact Scoring]
  D --> E[Recovery Plan Generator]
  E --> F[PDF Export]
  C --> G[Dashboard RTO/RPO and Coverage]
  H[Exercise Logs] --> G
```

## Core Features

- Asset registry with RTO/RPO and criticality tiers
- Dependency mapping between systems/services
- Business Impact Analysis scoring and disruption level classification
- Recovery plan authoring with PDF export (ReportLab)
- Tabletop exercise logging with outcomes and lessons learned
- Dashboard for continuity coverage and breach indicators
- JWT authentication and role checks (`admin`, `reviewer`)

## Folder Structure

```text
bcm-planner/
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── routes/
│   │   ├── assets.py
│   │   ├── bia.py
│   │   ├── plans.py
│   │   └── exercises.py
│   ├── services/
│   │   └── report_generator.py
│   └── database.py
├── frontend/
│   └── src/pages/
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

- Backend: `http://localhost:8002`
- Frontend: `http://localhost:5175`

## Auth

Use these demo accounts:

- `admin / admin123`
- `reviewer / review123`

## API Endpoints

- `POST /auth/login`
- `GET/POST /assets`
- `GET/POST /dependencies`
- `GET/POST /bia`
- `GET/POST /plans`
- `GET /plans/{asset_id}/pdf`
- `GET/POST /exercises`
- `GET /dashboard`

## Testing

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd tests && PYTHONPATH=.. pytest -q
```


