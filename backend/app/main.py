from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import get_settings
from app.db.mongodb import connect_to_mongo, close_mongo_connection
from app.db.chromadb import init_chroma_db
from app.db.store import init_demo_passenger
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.recommend import router as recommend_router
from app.api.media import router as media_router
from app.api.community import router as community_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cinema_taxi")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("🚕 Starting Cinema Taxi Backend (%s)...", settings.APP_ENV)
    
    # Initialize databases (non-blocking / resilient)
    try:
        await connect_to_mongo()
    except Exception as exc:
        logger.warning("MongoDB connection notice: %s", exc)

    try:
        init_chroma_db()
    except Exception as exc:
        logger.warning("ChromaDB initialization notice: %s", exc)

    # Initialize demo passenger profile and pre-seeded data
    try:
        await init_demo_passenger()
    except Exception as exc:
        logger.warning("Demo passenger initialization notice: %s", exc)

    yield

    logger.info("Stopping Cinema Taxi Backend...")
    await close_mongo_connection()


app = FastAPI(
    title="Cinema Taxi API",
    description="Full-stack AI/ML Media Discovery and Recommendation Engine",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:[0-9]+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(recommend_router)
app.include_router(media_router)
app.include_router(community_router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "online",
        "service": "Cinema Taxi Backend",
        "version": "1.0.0",
        "mode": "CPU-Optimized AI/ML"
    }


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to Cinema Taxi API. Hail your next watch at /docs"
    }
