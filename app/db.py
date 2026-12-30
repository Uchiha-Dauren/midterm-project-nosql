import os
import sys

from pymongo import MongoClient


def get_client():
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        sys.exit("Set the environment variable MONGODB_URI (see .env.example)")
    return MongoClient(uri, tz_aware=True)
