"""Database connection and utilities."""

from pymongo import MongoClient
from pymongo.database import Database as PyMongoDatabase
from core.settings import settings


class Database:
    """Database connection manager."""

    client: MongoClient | None = None
    database: PyMongoDatabase | None = None

    @classmethod
    def connect_db(cls):
        """Connect to MongoDB."""
        cls.client = MongoClient(settings.mongodb_url)
        cls.database = cls.client[settings.mongodb_database]
        print(f"✅ Connected to MongoDB: {settings.mongodb_database}")

    @classmethod
    def close_db(cls):
        """Close MongoDB connection."""
        if cls.client:
            cls.client.close()
            print("❌ Closed MongoDB connection")

    @classmethod
    def get_database(cls) -> PyMongoDatabase:
        """Get database instance."""
        if cls.database is None:
            raise RuntimeError("Database not initialized. Call connect_db() first.")
        return cls.database


# Singleton instance
db = Database()
