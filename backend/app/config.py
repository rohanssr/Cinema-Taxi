from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "Cinema Taxi"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # Security
    JWT_SECRET: str = "cinemataxi_super_secret_jwt_key_change_in_production_9f83a2c"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # MongoDB
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "cinema_taxi"

    # ChromaDB
    CHROMA_PERSIST_DIRECTORY: str = "./data/chroma"
    CHROMA_COLLECTION_NAME: str = "cinema_taxi_media"

    # TMDB API
    TMDB_READ_TOKEN: Optional[str] = None
    TMDB_API_BASE_URL: str = "https://api.themoviedb.org/3"

    # ML
    TORCH_NUM_THREADS: int = 4
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"

    class Config:
        env_file = (".env", "backend/.env", "../.env")
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
