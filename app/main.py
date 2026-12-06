from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.config import get_settings
from db.db_builders import build_database
from app.routers import addresses, export, forecast
from app.routers import assistant, health, layers, models, plan, summary

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tables and views are in place before
    # the first request is served.
    build_database().init()
    yield


app = FastAPI(
    title="Heating outages twin API",
    description="Digital twin of the outages in the district heating network of Sofia",
    version="0.1.0",
    lifespan=lifespan
)

# JSON and GeoJSON under /api, the health
# check at the root.
app.include_router(layers.router, prefix="/api", tags=["layers"])
app.include_router(summary.router, prefix="/api", tags=["summary"])
app.include_router(models.router, prefix="/api", tags=["models"])
app.include_router(plan.router, prefix="/api", tags=["plan"])
app.include_router(forecast.router, prefix="/api", tags=["forecast"])
app.include_router(addresses.router, prefix="/api", tags=["addresses"])
app.include_router(export.router, prefix="/api", tags=["export"])
app.include_router(assistant.router, prefix="/api", tags=["assistant"])
app.include_router(health.router)


# Local development server, which reloads
# on code changes in debug mode.
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=settings.debug)
