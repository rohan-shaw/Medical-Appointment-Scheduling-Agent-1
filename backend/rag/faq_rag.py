import json
import os
from .embeddings import get_text_embedding, get_query_embedding
from .vector_store import upsert_faq_data, query_vector_store
from typing import List, Dict, Any

def get_faq_answer(user_query: str) -> str:
    """
    Performs RAG to get an answer for a user's FAQ.
    [cite: 11]
    """
    print(f"RAG: Received query: {user_query}")
    
    # 1. Get embedding for the user's query
    query_embedding = get_query_embedding(user_query)
    
    if not query_embedding:
        return "I'm sorry, I had trouble understanding that question."
        
    # 2. Query the vector store for relevant FAQs
    top_k_results = query_vector_store(query_embedding, top_k=1) # Get the top 1 match
    
    if not top_k_results:
        # This means no relevant FAQ was found.
        # The agent logic (Step 4) will handle this (e.g., "I don't know").
        return "" 
        
    # 3. Return the answer from the top matching document
    # We stored the 'answer' in the metadata.
    retrieved_answer = top_k_results[0].get("answer", "")
    
    print(f"RAG: Found answer: {retrieved_answer}")
    return retrieved_answer

# --- Data Seeding Script ---
# You will run this file directly one time to load your data
# python -m backend.rag.faq_rag

def _load_and_prepare_data():
    """
    Loads data from clinic_info.json, generates embeddings,
    and prepares it for Pinecone.
    """
    data_path = r"C:\Users\SUJAL MERANI\Desktop\RohanShaw\appointment-scheduling-agent\data\clinic_info.json"

    print(f"Loading data from {data_path}")
    
    try:
        with open(data_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: {data_path} not found.")
        return
        
    faqs = data.get("faqs", [])
    vectors_to_upsert = []
    
    print(f"Found {len(faqs)} FAQs. Generating embeddings...")
    
    for i, faq in enumerate(faqs):
        # We will embed the 'question' to match against user queries
        question = faq.get("question", "")
        answer = faq.get("answer", "")
        
        if not question or not answer:
            continue
            
        embedding = get_text_embedding(question)
        
        if embedding:
            vectors_to_upsert.append({
                "id": f"faq_{i}",
                "values": embedding,
                "metadata": {
                    "question": question,
                    "answer": answer,
                    "category": faq.get("category", "general")
                }
            })
    
    print(f"Generated {len(vectors_to_upsert)} embeddings.")
    
    if vectors_to_upsert:
        upsert_faq_data(vectors_to_upsert)

if __name__ == "__main__":
    print("Starting FAQ data seeding process...")
    _load_and_prepare_data()
    print("Data seeding complete.")