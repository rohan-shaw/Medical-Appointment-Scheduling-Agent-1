from fastapi import APIRouter, HTTPException
from ..models.schemas import ChatInput, ChatOutput
from ..agent.scheduling_agent import SchedulingAgent

# Create an APIRouter
# This allows us to keep our API routes organized in separate files.
router = APIRouter()

@router.post("/chat", response_model=ChatOutput)
async def handle_chat_message(chat_input: ChatInput):
    """
    Main endpoint to handle a user's chat message.
    It uses the session_id to maintain conversation history.
    """
    try:
        # 1. Get the session ID and message from the request
        session_id = chat_input.session_id
        message = chat_input.message

        # 2. Create an agent instance for this session
        # The agent will automatically load or create the history
        agent = SchedulingAgent(session_id=session_id)

        # 3. Get the response from the agent
        agent_response = agent.get_response(message)

        # 4. Return the response
        return ChatOutput(
            response=agent_response,
            session_id=session_id
        )
        
    except Exception as e:
        print(f"Error in /chat endpoint: {e}")
        # Return a structured error
        raise HTTPException(
            status_code=500, 
            detail=f"An internal server error occurred: {str(e)}"
        )