import pytest
from unittest.mock import MagicMock, patch
from backend.agent.scheduling_agent import SchedulingAgent, TOOL_REGISTRY
from backend.tools import faq_tool

# Use pytest's 'mocker' fixture to easily create mocks
def test_agent_handles_faq_call(mocker):
    """
    Tests that the agent correctly identifies an FAQ and calls the
    `answer_faq` tool.
    """
    session_id = "test-faq-session"
    user_message = "What insurance do you accept?"
    
    # 1. Mock the external dependencies
    
    # Mock the `answer_faq` tool itself to return a fake answer
    # We patch it directly in the tool registry for this test
    mock_faq_answer = "We accept Test Insurance."
    mocker.patch.dict(TOOL_REGISTRY, {
        "answer_faq": MagicMock(return_value=mock_faq_answer)
    })
    
    # Mock the Gemini Model and Chat Session
    mock_chat_session = MagicMock()
    mock_gemini_model = MagicMock()
    mock_gemini_model.start_chat.return_value = mock_chat_session
    
    # --- This is the key part ---
    # We need to simulate the Gemini model's behavior:
    # 1. First response: A function call to `answer_faq`
    # 2. Second response: A text response after getting the tool's output
    
    # Mock the FunctionCall object
    mock_function_call = MagicMock()
    mock_function_call.name = "answer_faq"
    mock_function_call.args = {"query": user_message}

    # Mock the first response (tool call)
    mock_response_1 = MagicMock()
    mock_response_1.candidates[0].content.parts[0].function_call = mock_function_call
    
    # Mock the second response (text)
    mock_response_2 = MagicMock()
    # Set the function_call attribute to None to stop the loop
    mock_response_2.candidates[0].content.parts[0].function_call = None
    mock_response_2.candidates[0].content.parts[0].text = f"The agent says: {mock_faq_answer}"

    # Configure the mock chat session to return these responses in order
    mock_chat_session.send_message.side_effect = [
        mock_response_1,
        mock_response_2
    ]

    # Patch 'genai.GenerativeModel' to return our mock model
    mocker.patch('backend.agent.scheduling_agent.genai.GenerativeModel', return_value=mock_gemini_model)

    # 2. Run the test
    agent = SchedulingAgent(session_id=session_id)
    final_response = agent.get_response(user_message)

    # 3. Assert the results
    
    # Check that send_message was called twice
    assert mock_chat_session.send_message.call_count == 2
    
    # Check that our mock tool was called with the correct arguments
    TOOL_REGISTRY["answer_faq"].assert_called_once_with(query=user_message)
    
    # Check that the final response is what we expect
    assert final_response == f"The agent says: {mock_faq_answer}"
    
    # Check that the history was saved
    assert session_id in agent.CONVERSATION_HISTORY