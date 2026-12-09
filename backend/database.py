"""Shared PyMongo client; MongoDB creates collections on first write."""
import os
from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument

load_dotenv()
client = MongoClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
                     serverSelectionTimeoutMS=5000)
DB_NAME = os.getenv("MONGODB_DB", "All_problem_one_solutionDB")


def get_db():
    return client[DB_NAME]


def next_id(db, collection):
    counter = db.counters.find_one_and_update(
        {"_id": collection}, {"$inc": {"value": 1}}, upsert=True,
        return_document=ReturnDocument.AFTER)
    return counter["value"]


def initialize_database(db):
    db.command("ping")
    db.cities.create_index("id", unique=True)
    db.cities.create_index("name", unique=True)
    db.grievances.create_index("id", unique=True)
    db.grievances.create_index("reference_id", unique=True)
    for field in ("city", "category", "status", "created_at"):
        db.grievances.create_index(field)
