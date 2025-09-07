# seed.py
import os
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "appdb")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Очистим и вставим тестовые посты
db.posts.drop()
posts = [
    {"author": "Alice", "text": "Hello world", "tags": ["intro", "welcome"]},
    {"author": "Bob", "text": "FastAPI + MongoDB demo", "tags": ["python", "fastapi", "mongodb"]},
    {"author": "Carol", "text": "DevOps and Docker", "tags": ["devops", "docker"]},
    {"author": "Dave", "text": "NoSQL thoughts", "tags": ["nosql", "databases"]},
]
result = db.posts.insert_many(posts)
print("Inserted:", len(result.inserted_ids))
print("Total posts:", db.posts.count_documents({}))

