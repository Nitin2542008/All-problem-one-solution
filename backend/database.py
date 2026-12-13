import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def get_mongo_uri() -> str:
    uri = (
        os.getenv("MONGO_URI")
        or os.getenv("MONGODB_URI")
        or os.getenv("DATABASE_URL")
        or ""
    ).strip()

    if not uri:
        # Allow local dev fallback only if explicitly opted in
        if os.getenv("ALLOW_LOCAL_MONGO", "").lower() == "true":
            return "mongodb://localhost:27017"
        raise RuntimeError(
            "Missing MONGO_URI environment variable. Set MONGO_URI to your "
            "MongoDB Atlas connection string in Render Environment settings."
        )
    return uri


def get_mongo_client() -> MongoClient:
    uri = get_mongo_uri()
    return MongoClient(
        uri,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=10000,
    )


def get_database(db_name: str | None = None):
    client = get_mongo_client()
    resolved_db = (
        db_name
        or os.getenv("MONGO_DB_NAME")
        or "apos_db"
    )
    return client[resolved_db]


def ping_mongo() -> bool:
    try:
        client = get_mongo_client()
        client.admin.command("ping")
        return True
    except PyMongoError:
        return False
