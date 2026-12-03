import asyncio
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.matching import get_model
from app.routers import resumes, jobs, matches
from app.seed import seed_skills

DEFAULT_ORIGINS = "http://localhost:5173,http://localhost:3000"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", DEFAULT_ORIGINS).split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    await seed_skills()
    await asyncio.to_thread(get_model)
    yield


app = FastAPI(
    title="CV/Resume Matcher API",
    description="NLP-based resume-to-job matching service",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(matches.router)


@app.get("/")
async def root():
    return {"status": "ok", "message": "CV/Resume Matcher API is running"}