from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import Base, engine
from routers import transcript


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Mario - Interview Speaker Analysis", lifespan=lifespan)

app.include_router(transcript.router)
