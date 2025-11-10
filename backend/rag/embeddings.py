from sentence_transformers import SentenceTransformer
from typing import List
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Load the local embedding model once (fast after first load)
# You can switch models later if you want more accuracy or multilingual support
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_text_embedding(text: str) -> List[float]:
    """
    Generates an embedding for a single piece of text using a local model.
    """
    if not text.strip():
        return []
    try:
        return model.encode(text).tolist()
    except Exception as e:
        print(f"Error generating embedding for text: {text}\n{e}")
        return []

def get_text_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generates embeddings for a list of texts (batch version).
    """
    try:
        return model.encode(texts).tolist()
    except Exception as e:
        print(f"Error generating batch embeddings: {e}")
        return [[] for _ in texts]

def get_query_embedding(query: str) -> List[float]:
    """
    Generates an embedding for a user's query (same as document embedding).
    """
    return get_text_embedding(query)

def get_query_embeddings(queries: List[str]) -> List[List[float]]:
    return get_text_embeddings(queries)