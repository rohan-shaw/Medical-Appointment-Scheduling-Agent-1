from ..rag.faq_rag import get_faq_answer

def answer_faq(query: str):
    """
    Tool to answer a frequently asked question about the clinic.
    Use this for questions about insurance, parking, hours, location, etc. [cite: 53-70]
    Do not use this for scheduling.
    
    Args:
        query (str): The user's question.
    """
    print(f"Tool: answer_faq() called with query: {query}")
    return get_faq_answer(query)