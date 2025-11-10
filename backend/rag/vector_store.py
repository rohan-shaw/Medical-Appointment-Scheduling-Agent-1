import os
from pinecone import Pinecone, ServerlessSpec
from typing import List, Dict, Any

# Initialize Pinecone client
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
pc = Pinecone(api_key=PINECONE_API_KEY)

# Define our index name and dimension
# Google's embedding-001 model produces 768-dimensional vectors
INDEX_NAME = "medical-scheduling-agent"
VECTOR_DIMENSION = 768

def init_vector_store():
    """
    Initializes the Pinecone index.
    Creates it if it doesn't exist.
    """
    existing_indexes = [index.name for index in pc.list_indexes()]
    
    if INDEX_NAME not in existing_indexes:
        print(f"Creating new index: {INDEX_NAME}")
        pc.create_index(
            name=INDEX_NAME,
            dimension=VECTOR_DIMENSION,
            metric="cosine", # Cosine similarity is common for text embeddings
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1" # You can change this region
            )
        )
    else:
        print(f"Index '{INDEX_NAME}' already exists.")
    
    return pc.Index(INDEX_NAME)

# Get a handle to the index
try:
    index = init_vector_store()
except Exception as e:
    print(f"Error initializing Pinecone index: {e}")
    index = None

def upsert_faq_data(faq_data: List[Dict[str, Any]]):
    """
    Upserts FAQ data (embeddings and metadata) into the Pinecone index.
    
    Args:
        faq_data: A list of dictionaries, each with 'id', 'values' (embedding),
                  and 'metadata'.
    """
    if not index:
        print("Pinecone index not initialized. Aborting upsert.")
        return
        
    try:
        # Upsert data in batches (e.g., of 100) for efficiency
        for i in range(0, len(faq_data), 100):
            batch = faq_data[i:i+100]
            index.upsert(vectors=batch)
        print(f"Successfully upserted {len(faq_data)} FAQ vectors.")
    except Exception as e:
        print(f"Error upserting data to Pinecone: {e}")

def query_vector_store(query_embedding: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Queries the Pinecone index with a query embedding.
    """
    if not index:
        print("Pinecone index not initialized. Aborting query.")
        return []
        
    try:
        results = index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        # Format results to be more usable
        return [match['metadata'] for match in results.get('matches', [])]
    except Exception as e:
        print(f"Error querying Pinecone: {e}")
        return []