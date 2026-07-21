import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv


load_dotenv()


ASYNC_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:54321@localhost:5434/telemetry_db"
)

engine = create_async_engine(ASYNC_DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()

from models import Telemetry

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    """Инициализация TimescaleDB: создание hypertable"""
    async with engine.begin() as conn:
        # 1. Создаем таблицу
        await conn.run_sync(Base.metadata.create_all)
        print("Tables created")

        # 2. Превращаем в hypertable
        await conn.execute(text("""
            SELECT create_hypertable('telemetry', 'time', if_not_exists => TRUE);
        """))
        print("Hypertable created")

        # 3. Создаем индекс для быстрых запросов
        await conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_telemetry_sensor_time 
            ON telemetry (sensor_id, time DESC);
        """))
        print("Index created")

    return engine