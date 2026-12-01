import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from app.config import get_settings

logger = logging.getLogger("cinema_taxi.db")

client: Optional[AsyncIOMotorClient] = None
db: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo():
    global client, db
    settings = get_settings()
    try:
        candidate_client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=1000
        )
        # Actively test connection with a ping so we don't block operations if MongoDB is offline
        await candidate_client.admin.command("ping")
        client = candidate_client
        db = client[settings.MONGODB_DB_NAME]
        logger.info("Connected to MongoDB at %s", settings.MONGODB_URI)
    except Exception as exc:
        client = None
        db = None
        logger.warning("MongoDB not reachable at %s (%s). Falling back gracefully to in-memory store.", settings.MONGODB_URI, exc)


async def close_mongo_connection():
    global client
    if client:
        client.close()
        logger.info("MongoDB connection closed.")


def get_db() -> Optional[AsyncIOMotorDatabase]:
    return db
