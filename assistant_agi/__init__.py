"""
AssistantAGI - A Python package for an AI assistant with AGI capabilities.
"""

from .assistant import main
from strands import Agent
from .assistant import get_system_prompt, callback_handler

# Create and expose the agent instance
agent = Agent(
    system_prompt=get_system_prompt(),
    callback_handler=callback_handler
)

# Define the process function
def process(query):
    """
    Process a query using the agent.
    
    Args:
        query: The query to process
        
    Returns:
        The agent's response
    """
    return agent(query)

__version__ = "0.1.0"
