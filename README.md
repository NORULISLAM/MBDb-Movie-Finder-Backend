# Movies API

FastAPI + PostgreSQL + JWT. Search movies (TMDb), view details, and manage per-user favorites.
Clean, minimal, production-ready layout. Easy local run (Windows/macOS/Linux) + one-minute smoke tests.

---

## Stack

- **Language:** Python 3.11+
- **Framework:** FastAPI
- **Database:** PostgreSQL (Docker Compose)
- **Auth:** JWT (HS256)
- **ORM/Migrations:** SQLAlchemy + Alembic
- **HTTP Client:** httpx
- **Tests:** pytest
- **Docs:** OpenAPI (Swagger at `/docs`)
- **Ports:** API `8000`, Postgres `15432`

---

## Problem Statement Alignment

- **A**: `GET /movies?search={q}` — list movies filtered by search (falls back to popular when empty)
- **B**: `GET /movies/{id}` — movie details
- **C**: `POST /favorites/{id}` — mark as favorite (authenticated)
- **D**: `GET /favorites` — list user’s favorites (authenticated)

**Access control**

- Public: `/`, `/healthz`, `/movies`, `/movies/{id}`
- Private: `/favorites (GET)`, `/favorites/{id} (POST/DELETE)`

**Notes**: Favorite data is per-user. Movie catalog is live from TMDb; DB stores users and favorite movie IDs.

---

## Requirements

### Must have

- Python 3.11+ (or run entirely via Docker)
- Docker + Docker Compose
- TMDb v4 read token

### Nice to have

- `make` (optional)

---

## Environment Setup

Create a file **`.env.local`** at the repo root:

```ini
DATABASE_URL=postgresql+psycopg://app:app@localhost:15432/app
JWT_SECRET=change_me
JWT_ALG=HS256
JWT_EXPIRES_MIN=60
TMDB_BASE_URL=https://api.themoviedb.org/3

# choose ONE:
TMDB_API_KEY=your_v3_key
TMDB_READ_TOKEN=your_v4_bearer
```

---

## Docker

**Boot Postgres**

```bash
docker compose up -d
# Optionally watch logs:
# docker logs -f movies-postgres
```

**Reset stack**

```bash
docker compose down -v
docker compose up -d
```

---

## Install & Migrate

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -e .
$env:DATABASE_URL="postgresql+psycopg://app:app@localhost:15432/app"
python -m alembic upgrade head
```

### macOS/Linux

```bash
python -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -e .
export DATABASE_URL='postgresql+psycopg://app:app@localhost:15432/app'
alembic upgrade head
```

---

## Run

**Dev server**

```bash
uvicorn app.main:app --reload --port 8000
# Swagger: http://localhost:8000/docs
```

## Sceenshort

![alt text]({CA54FDE6-B0CF-4F97-B72C-CFC2A714E3D2}.png)

## ADD you JWT TOKEN value in here

![alt text]({156CA2A0-E71D-4C37-9E83-7DE791FE8460}.png)

**Healthcheck**

```bash
curl -i http://localhost:8000/healthz
# Expect: 200 OK
```

---

## Quick Reference

**Swagger usage**

1. Open `/docs`
2. `POST /auth/signup` (once) → 201 or 409
3. `POST /auth/login` → copy `access_token`
4. Click **Authorize** (lock) → paste: `Bearer <access_token>`
5. Test protected routes:

   - `GET /favorites`
   - `POST /favorites/{id}`
   - `DELETE /favorites/{id}`

**Endpoints**

```
GET    /                    # welcome
GET    /healthz             # liveness
GET    /movies              # ?search=term | popular when omitted
GET    /movies/{id}         # details
GET    /favorites           # auth required
POST   /favorites/{id}      # auth required
DELETE /favorites/{id}      # auth required (optional)
```

---

## 60-Second Smoke Tests (before test must run server ::uvicorn app.main:app --reload --port 8000

)

### Windows (PowerShell)

```powershell
# === Config ===
$BASE   = "http://localhost:8000"
$EMAIL  = "user@example.com"
$PASS   = "string"

Write-Host "1) Health"
Invoke-RestMethod -Method Get -Uri "$BASE/healthz"

Write-Host "2) Signup (ignore 409 if already exists)"
try {
  Invoke-RestMethod -Method Post -Uri "$BASE/auth/signup" `
    -ContentType "application/json" `
    -Body (@{ email=$EMAIL; password=$PASS } | ConvertTo-Json) | Out-Null
  "Signup OK"
} catch { $_.Exception.Response.StatusCode.Value__ }

Write-Host "3) Login → capture JWT"
$login = Invoke-RestMethod -Method Post -Uri "$BASE/auth/login" `
  -ContentType "application/json" `
  -Body (@{ email=$EMAIL; password=$PASS } | ConvertTo-Json)
$TOKEN = $login.access_token
"Got token: $($TOKEN.Substring(0,20))..."

Write-Host "4) Movies search (public)"
$movies = Invoke-RestMethod -Method Get -Uri "$BASE/movies?search=saga"
$firstId = $movies.items[0].id
"First movie id: $firstId"

Write-Host "5) Movie detail (public)"
Invoke-RestMethod -Method Get -Uri "$BASE/movies/$firstId" | Out-Null

Write-Host "6) Add Favorite (private)"
Invoke-RestMethod -Method Post -Uri "$BASE/favorites/$firstId" `
  -Headers @{ Authorization = "Bearer $TOKEN" } `
  -ContentType "application/json" `
  -Body "" | Out-Null

Write-Host "7) List Favorites (private)"
$favs = Invoke-RestMethod -Method Get -Uri "$BASE/favorites" `
  -Headers @{ Authorization = "Bearer $TOKEN" }
"Favorites count: $($favs.items.Count)"

Write-Host "8) Remove Favorite (private)"
Invoke-RestMethod -Method Delete -Uri "$BASE/favorites/$firstId" `
  -Headers @{ Authorization = "Bearer $TOKEN" } | Out-Null

Write-Host "9) Root (public)"
Invoke-RestMethod -Method Get -Uri "$BASE/"
"SMOKE TEST DONE"
```

### Bash alternative

```bash
BASE="http://localhost:8000"
EMAIL="user@example.com"
PASS="string"

curl -fsS "$BASE/healthz"
curl -fsS -X POST "$BASE/auth/signup" -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASS\"}" || true
TOKEN=$(curl -fsS -X POST "$BASE/auth/login" -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASS\"}" | jq -r .access_token)
MID=$(curl -fsS "$BASE/movies?search=saga" | jq -r .items[0].id)
curl -fsS "$BASE/movies/$MID" >/dev/null
curl -fsS -X POST "$BASE/favorites/$MID" -H "Authorization: Bearer $TOKEN" -d "" >/dev/null
curl -fsS "$BASE/favorites" -H "Authorization: Bearer $TOKEN"
curl -fsS -X DELETE "$BASE/favorites/$MID" -H "Authorization: Bearer $TOKEN" >/dev/null
```

---

## Testing

- Run tests:

  ```bash
  pytest -q
  ```

- Add integration tests for auth + favorites (E2E optional).

---

## Auth

- **Scheme:** HTTP Bearer (JWT)
- **JWT:** `HS256`, expiry = `${JWT_EXPIRES_MIN}` minutes

**Common 401 causes**

- Missing `Authorization: Bearer <token>` header
- Expired token
- Using a non-`HTTPBearer` dependency in FastAPI

---

## TMDb Client

**Credential selection**

- Prefer `TMDB_READ_TOKEN` (v4 Bearer) if present; else `TMDB_API_KEY` (v3 `?api_key=`)

**Routing**

- Search: `GET /movies?search=x` → TMDb `/search/movie`
- Popular: `GET /movies` (no search) → TMDb `/movie/popular`
- Detail: `GET /movies/{id}` → TMDb `/movie/{id}`

**Error mapping**

- `401/403`: Upstream credential error → return **502**
- `404`: Return **404**
- `429`: Rate limited → return **503**
- `timeout`: Return **504**

**Gotchas**

- Do **not** mix v4 Bearer with v3 `?api_key` param.
- Ensure `.env` is loaded in the running process.

---

## Troubleshooting

**Sign-up returns 500**

- **Cause**: Tables not created (Alembic not applied); missing deps (`passlib[bcrypt]`, `email-validator`)
- **Fix**: `alembic upgrade head`; `pip install -e .`

**TMDb not configured**

- **Cause**: Neither `TMDB_API_KEY` nor `TMDB_READ_TOKEN` set
- **Fix**: Set in `.env` and restart server

**PowerShell JSON escape**

- **Tip**: Use `ConvertTo/From-Json` or escape quotes for `curl.exe`

**DB connection fail**

- **Check**

  - `DATABASE_URL` matches compose (user=app, pass=app, db=app, port=15432)
  - `docker compose down -v && docker compose up -d` to reset

---

## Operational Checklist

- Endpoints: `/movies`, `/movies/{id}`, `/favorites (GET/POST/DELETE)`, `/auth/*`, `/healthz`
- Postgres up via Docker; Alembic applied
- TMDb credentials validated (v3 or v4)
- README steps verified on Windows + macOS/Linux
- Swagger available at `/docs`
- `pytest` passes (or stubs documented)

---

## Assumptions

- Movie catalog is external (TMDb). Only user accounts and favorite relations persist in DB.
- Favorites are idempotent (`POST` safe to repeat; `DELETE` removes).
- JWT secret and expiry are env-driven for local; rotate in prod.

---

---

## Copy-Paste Snippets

**Start everything**

```bash
docker compose up -d
# macOS/Linux
python -m venv .venv && source .venv/bin/activate && pip install -U pip && pip install -e . && export DATABASE_URL='postgresql+psycopg://app:app@localhost:15432/app' && alembic upgrade head && uvicorn app.main:app --reload --port 8000
# Windows (PowerShell)
py -3.11 -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -U pip; pip install -e .; $env:DATABASE_URL="postgresql+psycopg://app:app@localhost:15432/app"; python -m alembic upgrade head; uvicorn app.main:app --reload --port 8000
```

**One-liner verify**

```bash
curl -fsS http://localhost:8000/healthz && echo OK

```

## Use for easy in the future example env

```
APP_ENV=development

# Database

DATABASE_URL=postgresql+psycopg://app:app@localhost:15432/app

# Auth

JWT_SECRET=change_me
JWT_ALG=HS256
JWT_EXPIRES_MIN=60

# TMDb API (choose one credential type)

TMDB_BASE_URL=https://api.themoviedb.org/3

# TMDB_API_KEY=44f11d4cb371453b1916e6651d2fdb44

TMDB_READ_TOKEN=eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI0NGYxMWQ0Y2IzNzE0NTNiMTkxNmU2NjUxZDJmZGI0NCIsIm5iZiI6MTc2MDQ5MjY2Mi43MzQwMDAyLCJzdWIiOiI2OGVlZmM3NmE1NmVmOWJhZDQwNzRmMmQiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0._KXUdVeAQsnSBB1NHuZbFHJT6Vlqa1UnaW_aFBi0gh8


```
