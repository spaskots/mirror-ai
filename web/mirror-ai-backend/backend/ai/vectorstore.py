# -*- coding: utf-8 -*-
import os
from typing import Optional

import weaviate
from weaviate.classes.config import Property, DataType, Configure
from weaviate.exceptions import UnexpectedStatusCodeError
from weaviate.classes.query import Filter


COLLECTION_NAME = "episodic_memory"
EMBED_API = "http://ollama:11434"


def get_client():
    """
    Kreira v4 Weaviate klijenta.
    Pretpostavka: u docker mreži servis se zove 'weaviate'.
    Ako koristiš drugi host/port, promeni ovde.
    """
    url = os.getenv("WEAVIATE_URL", "http://weaviate:8080")

    # Ako ti ikad zatreba https, možeš da proveriš url.startswith("https")
    client = weaviate.connect_to_custom(
        http_host="weaviate",
        http_port=8080,
        http_secure=False,
        grpc_host="weaviate",
        grpc_port=50051,
        grpc_secure=False,
    )
    return client


def _embed_healthcheck(url: str) -> bool:
    # Za sada samo proverava da string nije prazan.
    # Ako želiš ozbiljniji healthcheck, pingni endpoint.
    return bool(url)


def ensure_collection(client):
    """
    Ako kolekcija postoji → vrati je.
    Ako ne postoji → kreiraj je sa novom šemom.
    """
    existing = client.collections.list_all()
    names = [x if isinstance(x, str) else x.name for x in existing]
    if COLLECTION_NAME in names:
        return client.collections.get(COLLECTION_NAME)

    if not _embed_healthcheck(EMBED_API):
        print("[WARN] Embedder endpoint may be unavailable:", EMBED_API)

    try:
        col = client.collections.create(
            name=COLLECTION_NAME,
            description="Episodic memory with psychological state layers.",
            vectorizer_config=[
                Configure.NamedVectors.text2vec_ollama(
                    name="title_vector",
                    source_properties=["conversation_summary"],
                    api_endpoint=EMBED_API,
                    model="nomic-embed-text",
                )
            ],
            properties=[
                # osnovno
                Property(name="title", data_type=DataType.TEXT),
                Property(name="conversation", data_type=DataType.TEXT),
                Property(name="conversation_summary", data_type=DataType.TEXT),

                # tagovi / teme
                Property(name="context_tags", data_type=DataType.TEXT_ARRAY),

                # psihološki slojevi – liste
                Property(name="wants", data_type=DataType.TEXT_ARRAY),
                Property(name="thinks", data_type=DataType.TEXT_ARRAY),
                Property(name="feels", data_type=DataType.TEXT_ARRAY),
                Property(name="hides", data_type=DataType.TEXT_ARRAY),
                Property(name="plans", data_type=DataType.TEXT_ARRAY),
                Property(name="host_direction", data_type=DataType.TEXT_ARRAY),

                # finalne metrike – ako hoćeš da ih koristiš kasnije za grafove / filtere
                Property(name="emotion", data_type=DataType.TEXT),
                Property(name="energy", data_type=DataType.NUMBER),
                Property(name="openness", data_type=DataType.NUMBER),
                Property(name="stress", data_type=DataType.NUMBER),

                Property(name="recommended_next_step", data_type=DataType.TEXT),
                Property(name="model_confidence", data_type=DataType.NUMBER),

                # opcioni tekst za kasnije analize (ako ih ikad dodaš u prompt)
                Property(name="what_worked", data_type=DataType.TEXT),
                Property(name="what_to_avoid", data_type=DataType.TEXT),

                # meta
                Property(name="timestamp", data_type=DataType.NUMBER),
                Property(name="session_id", data_type=DataType.TEXT),
            ],
        )
        return col

    except UnexpectedStatusCodeError as e:
        # Ako se desi race condition / već postoji
        if "already exists" in str(e).lower():
            return client.collections.get(COLLECTION_NAME)
        raise


def get_collection(client):
    ensure_collection(client)
    return client.collections.get(COLLECTION_NAME)


def episodic_recall(
    collection,
    query: str,
    limit: int = 2,
    session_id: Optional[str] = None,
):
    """
    Hybrid pretraga po conversation_summary (title_vector) + opciono filtriranje po session_id.
    """
    where = Filter.by_property("session_id").equal(session_id) if session_id else None
    return collection.query.hybrid(
        query=query,
        alpha=0.5,
        limit=limit,
        target_vector="title_vector",
        filters=where,
    )
