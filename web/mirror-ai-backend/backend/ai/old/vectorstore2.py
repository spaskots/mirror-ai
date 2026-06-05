# -*- coding: utf-8 -*-
import time
from typing import Optional
import weaviate
from weaviate.classes.config import Property, DataType, Configure
from weaviate.exceptions import UnexpectedStatusCodeError
from weaviate.classes.query import Filter
import os

# Lokalna konekcija; po potrebi prepravi na remote
def get_client():
    url = os.getenv("WEAVIATE_URL", "http://weaviate:8080")
    # v4 klijent:
    # client = weaviate.connect_to_custom(
    #     http_host="weaviate", http_port=8080, http_secure=url.startswith("https"),
    #     grpc_host="weaviate", grpc_port=50051, grpc_secure=url.startswith("https"),
    # )
    client = weaviate.connect_to_custom(
        http_host="weaviate", http_port=8080, http_secure=False,
        grpc_host="weaviate", grpc_port=50051, grpc_secure=False,
    )

    return client

COLLECTION_NAME = "episodic_memory"
# EMBED_API = "http://host.docker.internal:11434"  # prilagodi ako treba
EMBED_API = "http://ollama:11434"

def _embed_healthcheck(url: str) -> bool:
    return bool(url)

def ensure_collection(client):
    existing = client.collections.list_all()
    names = [x if isinstance(x, str) else x.name for x in existing]
    if COLLECTION_NAME in names:
        return client.collections.get(COLLECTION_NAME)

    if not _embed_healthcheck(EMBED_API):
        print("[WARN] Embedder endpoint may be unavailable:", EMBED_API)

    try:
        col = client.collections.create(
            name=COLLECTION_NAME,
            description="Collection containing historical chat interactions and takeaways.",
            vectorizer_config=[
                Configure.NamedVectors.text2vec_ollama(
                    name="title_vector",
                    source_properties=["conversation_summary"],
                    api_endpoint=EMBED_API,
                    model="nomic-embed-text",
                )
            ],
            properties=[
                Property(name="title", data_type=DataType.TEXT),
                Property(name="conversation", data_type=DataType.TEXT),
                Property(name="context_tags", data_type=DataType.TEXT_ARRAY),
                Property(name="conversation_summary", data_type=DataType.TEXT),
                Property(name="what_worked", data_type=DataType.TEXT),
                Property(name="what_to_avoid", data_type=DataType.TEXT),
                Property(name="timestamp", data_type=DataType.NUMBER),
                Property(name="session_id", data_type=DataType.TEXT),
            ],
        )
        return col
    except UnexpectedStatusCodeError as e:
        if "already exists" in str(e).lower():
            return client.collections.get(COLLECTION_NAME)
        raise

def get_collection(client):
    ensure_collection(client)
    return client.collections.get(COLLECTION_NAME)

def episodic_recall(collection, query: str, limit: int = 2, session_id: Optional[str] = None):
    where = Filter.by_property("session_id").equal(session_id) if session_id else None
    return collection.query.hybrid(
        query=query,
        alpha=0.5,
        limit=limit,
        target_vector="title_vector",
        filters=where,
    )
