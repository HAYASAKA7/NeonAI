from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.prompts import PromptTemplate

# Initialize models
basic_model = ChatOpenAI(model_name="gpt-3.5-turbo")
advanced_search_model = ChatOpenAI(model_name="gpt-5-search-api")
advanced_code_model = ChatOpenAI(model_name="gpt-5.1-codex-2025-10-14")

def dynamic_model_selection(user_message: str):
    """
    Dynamically select the appropriate model based on user input.
    
    Args:
        user_message: The user's message content
        
    Returns:
        ChatOpenAI: The selected model object
    """
    message_lower = user_message.lower()
    
    if any(keyword in message_lower for keyword in ["code", "python", "javascript", "function", "algorithm", "debug"]):
        return advanced_code_model
    elif any(keyword in message_lower for keyword in ["search", "find", "look up", "research", "information about"]):
        return advanced_search_model
    else:
        return basic_model

# Define tools for the agent
@tool
def get_current_time():
    """Get the current time"""
    from datetime import datetime
    return datetime.now().isoformat()

@tool
def search_information(query: str):
    """Search for information (placeholder)"""
    return f"Information about: {query}"

tools = [get_current_time, search_information]
