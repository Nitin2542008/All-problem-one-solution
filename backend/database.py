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
    resolved_db = db_name or os.getenv("MONGO_DB_NAME") or "apos_db"
    return get_mongo_client()[resolved_db]
    
def get_db(db_name: str | None = None):
    return get_database(db_name)

def ping_mongo() -> bool:
    try:
        client.admin.command("ping")
        return True
    except PyMongoError:
        return False
        
def initialize_database() -> bool:
    """Verify MongoDB connectivity and ensure core indexes without blocking boot."""
    try:
        database = get_database()
        database.command("ping")
        # Add idempotent index setup here if your collections use them, e.g.:
        # database.grievances.create_index("reference_id", unique=True)
        return True
    except (PyMongoError, RuntimeError) as exc:
        if os.getenv("STRICT_DB_INIT", "").lower() == "true":
            raise
        print(f"[WARN] initialize_database skipped/failed during startup: {exc}")
        return False

class _LazyProxy:
    def __init__(self, factory):
        self._factory = factory
        self._instance = None

    def _resolve(self):
        if self._instance is None:
            self._instance = self._factory()
        return self._instance

    def __getattr__(self, name: str):
        return getattr(self._resolve(), name)

    def __getitem__(self, key):
        return self._resolve()[key]


# Backward-compatible exports for existing imports like `from backend.database import client, db`
client = _LazyProxy(get_mongo_client)
db = _LazyProxy(get_database)
