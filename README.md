# FastAPI + Postgres (Docker Compose, laptop-first)

Private-cloud, laptop-first stack to make an internal analytics API **portable and auditable**.

## Quick Start (Dev)

```powershell
Copy-Item .env.example .env
docker compose --profile dev up -d --build
Invoke-WebRequest http://localhost:8000/health  | Out-Null
Invoke-WebRequest http://localhost:8000/ready   | Out-Null
```

App: http://localhost:8000/  
Health: `GET /health` (fast)  
Readiness: `GET /ready` (DB check)

## Prod-like (no ports)
```powershell
docker compose --profile prod up -d --build
```

## Env & Security
- Commit `.env.example` only (no secrets)
- Create local `.env` from it (ignored by git)
- API runs non-root

## Evidence Proxies

### 1) Image size
```powershell
docker images | findstr /I "fastapi python postgres"
```

### 2) Time-to-healthy
```powershell
powershell -File .\scripts\time_to_healthy.ps1
```

### 3) p95 burst latency
```powershell
powershell -File .\scripts\burst_p95.ps1
```

### 4) Docker stats
```powershell
docker stats --no-stream
```

### 5) RTO proxy
```powershell
powershell -File .\scripts\rto_ready.ps1
```

