# RailRaksha AI

![tests](https://github.com/Ashutosh1122p/RailRaksha-AI/actions/workflows/tests.yml/badge.svg)

Railway maintenance block planning: conflict detection, safety validation and a
constraint-based optimizer. MVP, built and tested on synthetic data.

## What works
- CSV import with validation, batch tracking and duplicate-file protection
  (stations, sections, trains, timetable versions, train movements, maintenance requests)
- Conflict detection (head-on, same-track overlap, minimum gap, capacity, train vs block),
  with a plain-language explanation for every conflict, and a time-distance graph
- Safety validation: 5 hard rules; if any rule fails, the block is rejected
- Optimizer (OR-Tools CP-SAT) compared against a greedy baseline, with mega-block merging.
  Every run, block and safety check is stored in the database
- 4-language UI (English, Hindi, Bengali, Tamil)
- Login with three roles: planner (import, optimizer), officer (approve / reject) and admin (both)
- The optimizer keeps approved blocks fixed and does not plan their requests again
- Officer approval flow (approve / reject with safety re-check) and an audit history
- Docker Compose setup and a CI workflow (backend tests and a frontend build on every push)

## Not built yet
User management screen, HTTPS setup, delay prediction, real data integration,
multi-corridor networks.

## Data
All data in this repository is synthetic. It is not real railway data. The safety
rule values are test values, not official railway rules. Any comparison numbers shown
in the app come from test data and are not claims about real savings.

## Assumptions
- A block closes the whole section (no track or chainage detail)
- Single-track and multi-track sections only; no signalling or loop lines
- The solver starts blocks on a 5-minute grid
- Mega-blocks merge only back-to-back blocks with compatible work categories
- Which work categories are compatible is a test assumption

## Stack
FastAPI, SQLAlchemy, Alembic, MySQL, OR-Tools | React, Vite, Tailwind, Framer Motion

## Run with Docker
```
cp .env.example .env        # Windows: Copy-Item .env.example .env
# edit .env and set your own passwords (letters, numbers, - and _ only)
docker compose up --build
docker compose exec backend python -m scripts.seed_test_data
docker compose exec backend python -m scripts.load_test_corridor
docker compose exec backend python -m scripts.create_user admin ADMIN
```
Open http://localhost:5173 (API on http://localhost:8000) and sign in.

## Users
There is no self sign-up. Create users (or reset a password) with
`python -m scripts.create_user <username> <ADMIN|PLANNER|OFFICER>`. Sessions last 8 hours.
Five wrong passwords lock an account for 15 minutes. Use HTTPS before putting this on a network.

## Run locally
```
cd backend
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m scripts.seed_test_data
python -m scripts.load_test_corridor
python -m scripts.create_user admin ADMIN
python -m uvicorn app.main:app --reload

cd frontend
npm install
npm run dev
```
Create `backend/.env` with DB_HOST, DB_PORT, DB_USER, DB_PASSWORD and DB_NAME.

## Tests
```
cd backend
python -m pytest tests -v
```