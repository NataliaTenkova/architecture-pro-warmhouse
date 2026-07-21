from contextlib import asynccontextmanager

from fastapi import FastAPI
import uvicorn

from database import init_db
import routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Telemetry Service",
    description="Сервис сбора и хранения телеметрии (TimescaleDB)",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(routes.router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8083)