import os
import threading
from typing import Any, Optional
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError

_CLIENT_LOCK = threading.Lock()
_CACHED_CLIENT: Optional[MongoClient] = None
_CACHED_URI: Optional[str] = None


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
    global _CACHED_CLIENT, _CACHED_URI
    uri = get_mongo_uri()

    with _CLIENT_LOCK:
        if _CACHED_CLIENT is not None and _CACHED_URI == uri:
            return _CACHED_CLIENT

        _CACHED_CLIENT = MongoClient(
            uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
            uuidRepresentation="standard",
        )
        _CACHED_URI = uri
        return _CACHED_CLIENT


def get_database(db_name: Optional[str] = None):
    resolved_db = (db_name or os.getenv("MONGO_DB_NAME") or "apos_db").strip()
    return get_mongo_client()[resolved_db]


def get_db(db_name: Optional[str] = None):
    return get_database(db_name)


def get_collection(name: str, db_name: Optional[str] = None):
    return get_database(db_name)[name]


def next_id(counter_name: str = "grievances", start: int = 1) -> int:
    """Atomically increment and return the next integer ID from MongoDB counters."""
    database = get_database()
    counters = database.counters

    doc = counters.find_one_and_update(
        {"_id": counter_name},
        {"$inc": {"seq": 1}},
        return_document=ReturnDocument.AFTER,
    )
    if doc and "seq" in doc:
        return int(doc["seq"])

    counters.update_one(
        {"_id": counter_name},
        {"$setOnInsert": {"seq": start - 1}},
        upsert=True,
    )
    doc = counters.find_one_and_update(
        {"_id": counter_name},
        {"$inc": {"seq": 1}},
        return_document=ReturnDocument.AFTER,
    )
    return int(doc["seq"]) if doc and "seq" in doc else start


def ping_mongo() -> bool:
    try:
        get_mongo_client().admin.command("ping")
        return True
    except (PyMongoError, RuntimeError):
        return False


def close_database() -> None:
    global _CACHED_CLIENT, _CACHED_URI
    with _CLIENT_LOCK:
        if _CACHED_CLIENT is not None:
            _CACHED_CLIENT.close()
            _CACHED_CLIENT = None
            _CACHED_URI = None


def initialize_database(*args: Any, **kwargs: Any) -> bool:
    """Verify MongoDB connectivity and create core indexes without blocking boot."""
    strict = bool(kwargs.get("strict", False)) or (
        os.getenv("STRICT_DB_INIT", "").lower() == "true"
    )
    try:
        database = get_database()
        database.command("ping")
        database.counters.create_index("_id")
        return True
    except (PyMongoError, RuntimeError) as exc:
        if strict:
            raise
        print(f"[WARN] initialize_database skipped/failed during startup: {exc}")
        return False


class _LazyProxy:
    def __init__(self, factory):
        self._factory = factory

    def _resolve(self):
        return self._factory()

    def __getattr__(self, name: str) -> Any:
        return getattr(self._resolve(), name)

    def __getitem__(self, key: Any) -> Any:
        return self._resolve()[key]

    def __repr__(self) -> str:
        return repr(self._resolve())


client = _LazyProxy(get_mongo_client)
db = _LazyProxy(get_database)

__all__ = [
    "client",
    "db",
    "get_mongo_uri",
    "get_mongo_client",
    "get_database",
    "get_db",
    "get_collection",
    "next_id",
    "ping_mongo",
    "close_database",
    "initialize_database",
]
