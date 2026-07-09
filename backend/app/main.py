from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routes import hcp, interactions, agent, analytics, seed
from app.routes import extraction

settings = get_settings()

app = FastAPI(
    title="AI-First CRM - HCP Interaction Management",
    description="Backend API for logging and managing HCP interactions with an AI (LangGraph + Groq) agent.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def root():
    return {"status": "ok", "service": "AI-First CRM Backend"}


@app.get("/health")
def health():
    return {"status": "healthy"}


app.include_router(hcp.router)
app.include_router(interactions.router)
app.include_router(agent.router)
app.include_router(analytics.router)
app.include_router(seed.router)
app.include_router(extraction.router)
app.include_router(agent.router)
