# app/main.py
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import re
from motor.motor_asyncio import AsyncIOMotorClient

# Pydantic models
class PostIn(BaseModel):
    author: str
    text: str
    tags: List[str] = Field(default_factory=list)

class PostOut(PostIn):
    id: str

app = FastAPI(title="Posts API (MongoDB)")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "appdb")

@app.on_event("startup")
async def startup_db_client():
    app.mongodb_client = AsyncIOMotorClient(MONGO_URI)
    app.db = app.mongodb_client[DB_NAME]
    # Создаем индекс по tags (ускорит поиск по тегам)
    await app.db.posts.create_index("tags")

@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongodb_client.close()

def post_helper(post_doc):
    return {
        "id": str(post_doc["_id"]),
        "author": post_doc.get("author"),
        "text": post_doc.get("text"),
        "tags": post_doc.get("tags", []),
    }

@app.post("/posts", response_model=PostOut, status_code=201)
async def create_post(post: PostIn):
    doc = post.dict()
    result = await app.db.posts.insert_one(doc)
    created = await app.db.posts.find_one({"_id": result.inserted_id})
    return post_helper(created)

@app.get("/posts", response_model=List[PostOut])
async def list_or_search_posts(
    tag: Optional[str] = Query(None, description="Search posts by tag (case-insensitive, partial match)"),
    skip: int = 0,
    limit: int = 50,
):
    query = {}
    if tag:
        regex = re.compile(re.escape(tag), re.IGNORECASE)
        query = {"tags": {"$in": [regex]}}

    cursor = app.db.posts.find(query).skip(skip).limit(limit)
    results = []
    async for doc in cursor:
        results.append(post_helper(doc))
    return results

@app.get("/posts/{post_id}", response_model=PostOut)
async def get_post(post_id: str):
    from bson import ObjectId
    try:
        oid = ObjectId(post_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid post id")
    post = await app.db.posts.find_one({"_id": oid})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post_helper(post)

