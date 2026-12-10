
"""MongoDB Atlas connection for ReqBridge."""

import os
import certifi

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.database import Database

load_dotenv(
    dotenv_path=os.path.join(
        os.path.dirname(__file__),
        "../../../../.env"
    )
)

_client: MongoClient | None = None


def connect_to_mongodb() -> Database:
    """Return the ReqBridge MongoDB database."""

    global _client

    uri = os.getenv("MONGODB_URI")
    database_name = os.getenv("MONGODB_DATABASE")

    if not uri or not database_name:
        raise ValueError(
            "MONGODB_URI or MONGODB_DATABASE is missing."
        )

    if _client is None:
        _client = MongoClient(
            uri,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=10000,
            connect=False,
        )

    return _client[database_name]
