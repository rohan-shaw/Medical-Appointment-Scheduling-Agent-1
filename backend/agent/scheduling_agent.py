import os
import google.generativeai as genai
from .prompts import SYSTEM_PROMPT
from ..tools import availability_tool, booking_tool, faq_tool
from typing import Dict, List, Any

# Configure the Gemini client
try:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except AttributeError:
    print("Error: GOOGLE_API_KEY not found or invalid.")
    exit(1)

# --- Define the Tools for the Gemini Model ---
# We list all the functions the model can call.
GEMINI_TOOLS = [
    availability_tool.get_appointment_types,
    availability_tool.check_availability,
    booking_tool.create_appointment,
    faq_tool.answer_faq,
]

# --- Tool-to-Function Mapping ---
# This dictionary maps the string name of the tool (as called by the LLM)
# to the actual Python function.
TOOL_REGISTRY = {
    "get_appointment_types": availability_tool.get_appointment_types,
    "check_availability": availability_tool.check_availability,
    "create_appointment": booking_tool.create_appointment,
    "answer_faq": faq_tool.answer_faq,
}

# In-memory session/history store.
# In production, this would be a database (e.g., Redis).
CONVERSATION_HISTORY: Dict[str, List[Dict[str, Any]]] = {}

class SchedulingAgent:
    """
    The main conversational agent class.
    It manages the conversation flow, tool use, and history.
    """
    def __init__(self, session_id: str = "default-session"):
        self.session_id = session_id
        
        # Initialize the GenerativeModel
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash-lite", # Use a powerful model for tool use
            system_instruction=SYSTEM_PROMPT,
            tools=GEMINI_TOOLS
        )
        
        # Get or create the conversation history for this session
        if session_id not in CONVERSATION_HISTORY:
            CONVERSATION_HISTORY[session_id] = []
            
        self.history = CONVERSATION_HISTORY[session_id]
        
        # Start the chat session
        self.chat_session = self.model.start_chat(history=self.history)

    def _save_history(self):
        """Saves the current chat session history back to our in-memory store."""
        CONVERSATION_HISTORY[self.session_id] = self.chat_session.history

    def get_response(self, user_message: str) -> str:
        """
        Gets a response from the agent, handling tool calls recursively.
        """
        try:
            # Send the user message to the chat session
            print(f"User (Session: {self.session_id}): {user_message}")
            response = self.chat_session.send_message(user_message)
            
            # Check if the model wants to call a tool
            while response.candidates[0].content.parts[0].function_call:
                function_call = response.candidates[0].content.parts[0].function_call
                
                # 1. Find the tool to call
                tool_name = function_call.name
                if tool_name not in TOOL_REGISTRY:
                    raise ValueError(f"Unknown tool: {tool_name}")
                
                tool_function = TOOL_REGISTRY[tool_name]
                
                # 2. Extract arguments
                tool_args = {key: value for key, value in function_call.args.items()}
                
                # 3. Call the tool function
                print(f"Agent: Calling tool '{tool_name}' with args: {tool_args}")
                tool_response = tool_function(**tool_args)
                
                # 4. Send the tool response back to the model
                print(f"Tool Response: {tool_response}")
                response = self.chat_session.send_message(
                    genai.Part.from_function_response(
                        name=tool_name,
                        response={"result": str(tool_response)} # Send result as a string
                    )
                )

            # Once the loop finishes, the model has a text response
            final_response = response.candidates[0].content.parts[0].text
            print(f"Agent (Session: {self.session_id}): {final_response}")
            
            # Save history and return
            self._save_history()
            return final_response

        except Exception as e:
            print(f"Error in agent get_response: {e}")
            self._save_history() # Save even if there was an error
            return "I'm sorry, I encountered an error. Could you please try that again?"