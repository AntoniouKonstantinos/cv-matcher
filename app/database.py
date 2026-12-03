import os
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
DEFAULT_DATABASE_URL = f"sqlite+aiosqlite:///{os.path.join(BASE_DIR, 'instance', 'cvmatcher.db')}"


def build_engine_config(raw_url):
    if raw_url.startswith("sqlite"):
        return raw_url, {}

    parts = urlsplit(raw_url)
    query = dict(parse_qsl(parts.query))
    sslmode = query.pop("sslmode", None)
    query.pop("channel_binding", None)

    connect_args = {}
    if sslmode and sslmode != "disable":
        connect_args["ssl"] = sslmode

    url = urlunsplit(
        ("postgresql+asyncpg", parts.netloc, parts.path, urlencode(query), parts.fragment)
    )
    return url, connect_args


DATABASE_URL, CONNECT_ARGS = build_engine_config(
    os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args=CONNECT_ARGS,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)
    async with engine.begin() as conn:
        from app import models
        await conn.run_sync(Base.metadata.create_all)