# Nara & Kawan Semesta — Virtual Studio

Local-first foundation for the Nara & Kawan Semesta AI Animation Studio.

## Start the local services

Requirements: Docker Desktop with Docker Compose v2.

1. Copy `.env.example` to `.env`.
2. Replace every `replace-with-a-random-hex-secret` value with a unique random secret. In PowerShell, generate one with:

   ```powershell
   node -p "require('crypto').randomBytes(32).toString('hex')"
   ```

### Tag existence check

Run all four checks before `docker compose up`:

```powershell
docker manifest inspect pgvector/pgvector:0.8.7-pg17
if ($LASTEXITCODE -ne 0) { throw "pgvector image tag is unavailable." }

docker manifest inspect n8nio/n8n:2.50.3
if ($LASTEXITCODE -ne 0) { throw "n8n image tag is unavailable." }

docker manifest inspect python:3.13.18-slim
if ($LASTEXITCODE -ne 0) { throw "Python image tag is unavailable." }

docker manifest inspect node:24.20.0-alpine3.23
if ($LASTEXITCODE -ne 0) { throw "Node image tag is unavailable." }
```

Start all services:

   ```powershell
   docker compose up --build
   ```

The API applies Alembic migrations during startup. The frontend is served at <http://localhost:5173>, the API at <http://localhost:8000>, Swagger at <http://localhost:8000/docs>, and n8n at <http://localhost:5678>. PostgreSQL is bound to localhost only.

Check backend and database readiness at <http://localhost:8000/health>. Assets are stored under `data/assets/`; PostgreSQL and n8n state use persistent Docker volumes.

Stop services with `docker compose down`. This preserves volumes. Do not use `docker compose down -v` unless you intend to delete local database and n8n data.

## Core API

The initial `/api/v1` endpoints are:

| Method | Path | Purpose |
|---|---|---|
| GET, POST | `/api/v1/projects` | List or create projects |
| GET | `/api/v1/projects/{id}` | Read a project |
| GET | `/api/v1/agents` | List agents |
| GET | `/api/v1/agents/{code}` | Read an agent by code |
| GET, POST | `/api/v1/episodes` | List or create episodes |
| GET | `/api/v1/episodes/{id}` | Read an episode |
| GET | `/api/v1/episodes/{id}/artifacts` | List episode artifacts |
| GET | `/api/v1/tasks/{id}` | Read a task |
| POST | `/api/v1/episodes/{id}/produce` | Idempotent production stub |
| POST | `/api/v1/internal/agent-runs` | Authenticated, idempotent agent-run stub |
| POST | `/api/v1/internal/tasks/{id}/complete` | Authenticated task callback stub |
| POST | `/api/v1/internal/tasks/{id}/fail` | Authenticated task callback stub |

The production and agent-run stubs require an `Idempotency-Key` header (24-hour TTL) and return `202 Accepted` with `dispatch_status: "not_started"`; they do not call n8n or execute an agent. Task callback stubs also return `202`, but do not change task state. All `/api/v1/internal/*` endpoints require `X-Internal-Key`, matched against `INTERNAL_API_KEY` from `.env`. API errors use the G1 `error` envelope with `code`, `message`, `details`, and `request_id`.

## Agent runtime infrastructure

The initial runtime foundation provides `BaseAgent`, `AgentRegistry`, structured task/response models, a file-based prompt loader, `OpenAIAdapter`, and `MockLLMProvider`. Prompt files use `apps/api/app/agents/prompts/{agent_code}/{version}.md`; the loaded prompt's SHA-256 is included in the agent response. `OpenAIAdapter` reads `OPENAI_API_KEY` from settings/environment, applies a 30-second request timeout by default, and performs no more than three retries. Tests use the mock provider or injected clients and do not call OpenAI.

No concrete agents or API execution routes use this infrastructure yet. No OpenAI calls are made during normal application startup or by the current API endpoints.

## Runtime verification

Run these checks in PowerShell from the repository root after preparing `.env`. They verify the pinned Compose configuration, build/start all four services, apply the initial migration against a fresh database, check service health and database isolation, and prove a database record survives a container restart. The first run must use an empty PostgreSQL volume so the init scripts create the separate application and n8n databases/roles. Existing volumes are not deleted by these instructions.

```powershell
$ErrorActionPreference = "Stop"

# The foundation makes no OpenAI calls. Use a disposable non-empty value for this
# configuration check if OPENAI_API_KEY is blank in .env; never use a real key here.
$envLines = Get-Content .env
$openAiConfigLine = $envLines | Where-Object { $_ -match '^OPENAI_API_KEY=' } | Select-Object -First 1
$openAiValue = $openAiConfigLine -replace '^OPENAI_API_KEY=', ''
if (-not $openAiValue -or $openAiValue -eq '""' -or $openAiValue -eq "''") {
  $openAiTestKey = node -p "require('crypto').randomBytes(32).toString('hex')"
  if ($openAiConfigLine) {
    $envLines -replace '^OPENAI_API_KEY=.*$', "OPENAI_API_KEY=$openAiTestKey" |
      Set-Content -Encoding ascii .env
  } else {
    Add-Content -Encoding ascii .env "OPENAI_API_KEY=$openAiTestKey"
  }
}

docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw "Compose configuration is invalid." }

docker compose up -d --build
if ($LASTEXITCODE -ne 0) { throw "Service build/start failed." }

function Test-StackHealthy {
  foreach ($service in @("postgres", "api", "web", "n8n")) {
    $containerOutput = docker compose ps -q $service
    if ($LASTEXITCODE -ne 0 -or -not $containerOutput) { return $false }
    $containerId = ($containerOutput | Select-Object -First 1).Trim()
    $healthState = docker inspect --format '{{.State.Health.Status}}' $containerId
    if ($LASTEXITCODE -ne 0 -or $healthState.Trim() -ne "healthy") { return $false }
  }
  return $true
}

$deadline = (Get-Date).AddMinutes(5)
$healthy = $false
do {
  if (Test-StackHealthy) {
    $healthy = $true
    break
  }
  Start-Sleep -Seconds 5
} while ((Get-Date) -lt $deadline)

if (-not $healthy) {
  docker compose ps
  throw "All four services did not become healthy before the timeout."
}

docker compose ps
$apiHealth = Invoke-RestMethod http://localhost:8000/health -TimeoutSec 5
if ($apiHealth.status -ne "ok" -or $apiHealth.database -ne "ok") { throw "API health check failed." }

docker compose exec -T postgres psql -U postgres -d nara -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector'; SELECT format_type(a.atttypid, a.atttypmod) AS embedding_type, a.atttypmod = -1 AS embedding_has_no_fixed_dimension, NOT EXISTS (SELECT 1 FROM pg_index i WHERE i.indrelid = 'memories'::regclass AND a.attnum = ANY(i.indkey)) AS embedding_has_no_index FROM pg_attribute a WHERE a.attrelid = 'memories'::regclass AND a.attname = 'embedding'; SELECT has_database_privilege('n8n', 'nara', 'CONNECT') AS n8n_can_connect_app_db, has_schema_privilege('n8n', 'public', 'USAGE') AS n8n_can_use_app_schema;"
if ($LASTEXITCODE -ne 0) { throw "Database extension/schema checks failed." }

$markerId = [guid]::NewGuid().ToString()
$insertMarker = "INSERT INTO memories (id, category, content, status) VALUES ('$markerId', 'runtime-check', 'restart-persistence-check', 'Draft');"
docker compose exec -T postgres psql -U postgres -d nara -c $insertMarker
if ($LASTEXITCODE -ne 0) { throw "Could not create the persistence-check record." }

docker compose restart
if ($LASTEXITCODE -ne 0) { throw "Container restart failed." }

$deadline = (Get-Date).AddMinutes(5)
$healthy = $false
do {
  if (Test-StackHealthy) {
    $healthy = $true
    break
  }
  Start-Sleep -Seconds 5
} while ((Get-Date) -lt $deadline)

if (-not $healthy) {
  docker compose ps
  throw "Services did not become healthy after restart."
}

$checkMarker = "SELECT count(*) FROM memories WHERE id = '$markerId';"
$persisted = docker compose exec -T postgres psql -At -U postgres -d nara -c $checkMarker
if ($LASTEXITCODE -ne 0 -or $persisted.Trim() -ne "1") {
  throw "The persistence-check record did not survive the restart."
}
$apiHealth = Invoke-RestMethod http://localhost:8000/health -TimeoutSec 5
if ($apiHealth.status -ne "ok" -or $apiHealth.database -ne "ok") { throw "Post-restart API health check failed." }

$removeMarker = "DELETE FROM memories WHERE id = '$markerId';"
docker compose exec -T postgres psql -U postgres -d nara -c $removeMarker
if ($LASTEXITCODE -ne 0) { throw "Could not remove the persistence-check record." }

Write-Output "Runtime verification passed: Compose, fresh migration, service health, DB isolation, and restart persistence."
```

Also record the required migration, extension, and configuration checks. The credential filter must return populated values and reject empty or placeholder fields; the PowerShell output redacts values before displaying them:

```powershell
docker compose exec -T api uv run --no-sync alembic current
if ($LASTEXITCODE -ne 0) { throw "Could not read the current Alembic revision." }

docker compose exec -T postgres psql -U postgres -d nara -c '\dx vector'
if ($LASTEXITCODE -ne 0) { throw "Could not verify the pgvector extension." }

$expandedConfig = docker compose config
if ($LASTEXITCODE -ne 0) { throw "Could not render the Compose configuration." }
$credentialMatches = $expandedConfig | Select-String -Pattern "(api_key|secret|password)" -CaseSensitive:$false
if (-not $credentialMatches) { throw "Compose config did not return credential fields." }
if ($credentialMatches | Where-Object { $_.Line -match ':\s*(""|changeme\S*|replace-with\S*|<[^>]*>|$)' }) {
  throw "Compose config contains an empty or placeholder credential."
}
$credentialMatches | ForEach-Object { $_.Line -replace '(:\s*).+$', '$1[REDACTED]' }
Write-Output "PASS: Compose credential fields are populated (values redacted for local output)."
```

The persistence check inserts a record, restarts the stack, waits until all four Docker health checks report `healthy`, then selects and asserts that record. The database query should report the `vector` extension, `embedding_type` equal to `vector`, `embedding_has_no_fixed_dimension` true, `embedding_has_no_index` true, and both n8n access checks false. After a successful run, use `docker compose down` to stop the services while retaining their data volumes. Do not use `docker compose down -v` for local verification.

### CI runtime verification

The manual `workflow_dispatch` workflow at `.github/workflows/runtime-verify.yml` runs the same runtime checks on `ubuntu-latest`, including migration, service health, vector extension, populated credential grep, and database persistence across a restart. Ephemeral CI credentials are masked in logs. The workflow always runs `docker compose down -v` to remove only the CI runner's test volumes; on failure it emits `docker compose ps`, full service logs, and the current Alembic revision before cleanup.

CI is an additional path for collecting runtime evidence when local Docker is unavailable, not a substitute for local runtime verification. The owner has accepted Tahap 1 as runtime verified; this workflow can also verify later migrations, including migration `0002`, after they are pushed. **Verification with Docker Desktop/WSL2 on the intended local environment remains required before MVP release.**

## Current implementation boundary

The current API includes foundational project, agent, episode, task, and artifact reads/writes. Production dispatch and agent execution remain explicit stubs until their later approved phases. No character attributes are inferred from names, and no AI-generated content is represented as real output.
