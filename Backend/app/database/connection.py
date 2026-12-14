
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import MONGODB_URL, DATABASE_NAME

_client = None


def get_client():
    global _client

    if _client is None:
        _client = MongoClient(
            MONGODB_URL,
            serverSelectionTimeoutMS=5000,
        )

    return _client


def get_database():
    return get_client()[DATABASE_NAME]


def check_database_connection():
    try:
        get_client().admin.command("ping")
        return True
    except PyMongoError:
        return False


def close_database_connection():
    global _client

    if _client is not None:
        _client.close()
        _client = None
