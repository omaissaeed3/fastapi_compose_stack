import os, asyncio, asyncpg
from fastapi import FastAPI, Response, status

app = FastAPI(title="Analytics API")
POOL: asyncpg.Pool | None = None

async def _make_pool_with_retries(dsn: str, attempts: int = 30, delay: float = 1.0):
    last_err = None
    for _ in range(attempts):
        try:
            return await asyncpg.create_pool(dsn=dsn, min_size=1, max_size=5)
        except Exception as e:
            last_err = e
            await asyncio.sleep(delay)
    raise last_err

@app.on_event("startup")
async def startup():
    global POOL
    dsn = os.getenv("DATABASE_URL")
    if not dsn:
        raise RuntimeError("DATABASE_URL not set")
    # Retry so the API can come up even if Postgres is still starting
    POOL = await _make_pool_with_retries(dsn)

@app.get("/health")
async def health():
    # Fast, in-process liveness check (no external deps)
    return {"status": "ok"}

@app.get("/ready")
async def ready(response: Response):
    # Dependency-aware readiness: verifies DB round-trip
    global POOL
    if POOL is None:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"ready": False, "reason": "pool-not-initialized"}
    try:
        async with POOL.acquire() as conn:
            await conn.execute("SELECT 1;")
        return {"ready": True}
    except Exception as e:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"ready": False, "reason": str(e)}

@app.on_event("shutdown")
async def shutdown():
    global POOL
    if POOL is not None:
        await POOL.close()
    # Let uvicorn finish graceful shutdown
    await asyncio.sleep(0)
