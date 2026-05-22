import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any
from .config import VECTOR_STORE_PATH

VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)
client = chromadb.PersistentClient(path=str(VECTOR_STORE_PATH))
collection = client.get_or_create_collection(name="pdf_chunks")


def add_chunks(ids: List[str], texts: List[str], metadatas: List[Dict[str, Any]], embeddings: List[List[float]]):
    collection.add(
        ids=ids,
        metadatas=metadatas,
        documents=texts,
        embeddings=embeddings,
    )


def query_chunks(query_embedding: List[float], top_k: int = 4):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=['documents', 'metadatas', 'distances', 'ids'],
    )
    hits = []
    for idx in range(len(results['ids'][0])):
        hits.append({
            'id': results['ids'][0][idx],
            'text': results['documents'][0][idx],
            'metadata': results['metadatas'][0][idx],
            'distance': results['distances'][0][idx],
        })
    return hits


def count_chunks() -> int:
    return collection.count()['count']
