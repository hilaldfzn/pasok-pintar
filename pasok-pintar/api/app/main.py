from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.extension import _rate_limit_exceeded_handler

from app.core.settings import get_settings
from app.routers import (
    admin,
    alerts,
    auth,
    credit,
    export_readiness,
    health,
    match,
    prices,
    sales,
    stats,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.enable_scheduler:
        from app.pipeline.jobs import start_scheduler

        scheduler = start_scheduler()
        yield
        scheduler.shutdown(wait=False)
    else:
        yield


app = FastAPI(
    title="PasokPintar API",
    version="0.1.0",
    description="AI-Powered Supply Chain Intelligence untuk UMKM Indonesia",
    lifespan=lifespan,
)

app.state.limiter = auth.limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,  # explicit allowlist, never "*"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_V1 = "/api/v1"

app.include_router(health.router)
app.include_router(auth.router, prefix=API_V1)
app.include_router(admin.router, prefix=API_V1)
app.include_router(prices.router, prefix=API_V1)
app.include_router(alerts.router, prefix=API_V1)
app.include_router(match.router, prefix=API_V1)
app.include_router(sales.router, prefix=API_V1)
app.include_router(credit.router, prefix=API_V1)
app.include_router(export_readiness.router, prefix=API_V1)
app.include_router(stats.router, prefix=API_V1)
