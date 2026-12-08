
"""MongoDB Atlas connection for ReqBridge."""

import os

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.database import Database

load_dotenv()

_client: MongoClient | None = None


def connect_to_mongodb() -> Database:
    """Return the ReqBridge database without forcing a connection check."""

    global _client

    uri = os.getenv("MONGODB_URI")
    database_name = os.getenv("MONGODB_DATABASE")

    if not uri or not database_name:
        raise ValueError(
            "MONGODB_URI or MONGODB_DATABASE is missing from .env"
        )

    if _client is None:
        _client = MongoClient(
            uri,
            serverSelectionTimeoutMS=5000,
            connect=False,
        )

    return _client[database_name]
