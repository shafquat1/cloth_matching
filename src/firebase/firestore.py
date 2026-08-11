from datetime import datetime, timezone
from google.cloud.firestore_v1.base_vector_query import DistanceMeasure
from google.cloud.firestore_v1.vector import Vector
from src.firebase.client import get_firestore

COLLECTION = "clothing_articles"


def save_article(article_data: dict, embedding: list[float]) -> str:
    """Save a clothing article with its embedding to Firestore. Returns document ID."""
    db = get_firestore()
    doc_data = {**article_data, "embedding": Vector(embedding), "created_at": datetime.now(timezone.utc)}
    _, doc_ref = db.collection(COLLECTION).add(doc_data)
    return doc_ref.id


def vector_search(query_embedding: list[float], gender: str, limit: int = 20) -> list[dict]:
    """Find clothing articles nearest to query_embedding, filtered by gender."""
    db = get_firestore()
    collection = db.collection(COLLECTION)

    results = collection.find_nearest(
        vector_field="embedding",
        query_vector=Vector(query_embedding),
        distance_measure=DistanceMeasure.COSINE,
        limit=limit,
    ).stream()

    articles = []
    for doc in results:
        data = doc.to_dict()
        data["id"] = doc.id
        # Remove non-serialisable vector field
        data.pop("embedding", None)
        # Gender filter: keep article if it matches or is unisex
        article_gender = data.get("gender", "unisex")
        if gender.lower() == "unisex" or article_gender == "unisex" or article_gender == gender.lower():
            articles.append(data)

    return articles


def list_articles(limit: int = 100) -> list[dict]:
    """Return all clothing articles (for browsing)."""
    db = get_firestore()
    docs = db.collection(COLLECTION).order_by("created_at", direction="DESCENDING").limit(limit).stream()
    articles = []
    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id
        data.pop("embedding", None)
        articles.append(data)
    return articles
