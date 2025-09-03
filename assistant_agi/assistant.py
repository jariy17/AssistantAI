"""
Assistant module for AssistantAGI package.
"""

from strands import Agent
from strands_tools import calculator
import sys
import logging
import os.path
import datetime

# Create logs directory if it doesn't exist
logs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
os.makedirs(logs_dir, exist_ok=True)

# Configure logger
logger = logging.getLogger("assistant_agi")
logger.setLevel(logging.DEBUG)

# Create file handler for assistant logs
log_file_path = os.path.join(logs_dir, 'assistant.log')
file_handler = logging.FileHandler(log_file_path)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# Configure strands logger to use file handler
strands_logger = logging.getLogger("strands")
strands_logger.setLevel(logging.DEBUG)
strands_logger.addHandler(file_handler)

# Configure root logger
root_logger = logging.getLogger()
if root_logger.handlers:
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
root_logger.addHandler(file_handler)

# Import the callback handler
from .callbacks import callback_handler

# Import tools
from .tools.resy_api_tool import resy_api
from .tools.datetime_tool import get_current_datetime
from .tools.location_tool import get_current_location
from .tools.caldav_tool import caldav_calendar
import jinja2
import os

# Set up Jinja2 environment for templates
template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts')
jinja_env = jinja2.Environment(loader=jinja2.FileSystemLoader(template_dir))

def get_system_prompt(model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0"):
    """
    Load the system prompt template for the specified model and render it.
    
    Args:
        model_id: The ID of the model to use
        
    Returns:
        The rendered system prompt
    """
    # Get current date and time information
    now = datetime.datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M:%S")
    day_of_week = now.strftime("%A")
    week_of_year = now.strftime("%U")
    
    # Try to get location information
    try:
        location_info = get_current_location()
        user_location = {
            "city": location_info.get("city", "Unknown"),
            "region": location_info.get("region", "Unknown"),
            "country": location_info.get("country", "Unknown"),
            "timezone": location_info.get("timezone", "Unknown"),
            "latitude": location_info.get("latitude", "Unknown"),
            "longitude": location_info.get("longitude", "Unknown")
        }
    except Exception as e:
        logger.warning(f"Could not get location information: {str(e)}")
        user_location = None
    
    template_name = f"{model_id}.system_prompt.jinja"
    try:
        template = jinja_env.get_template(template_name)
        return template.render(
            current_date=current_date,
            current_time=current_time,
            day_of_week=day_of_week,
            week_of_year=week_of_year,
            user_location=user_location
        )
    except jinja2.exceptions.TemplateNotFound:
        logger.warning(f"Template {template_name} not found, using default system prompt")
        return "You are a helpful assistant that tracks calendars, books restaurant reservations, and buys concert tickets."


def render_goodbye_message():
    """Display a goodbye message when the user exits."""
    print("\nAssistant: Goodbye! Have a great day!")
    logger.info("User exited the application")

def main():
    """
    Main function to run the assistant interactively.
    """
    print("" \
    "Hi, I'm your assistant that tracks your calendar and that can book reservations in restaurants and buy concert tickets. Ask me any questions and requests. ")
    logger.info("Assistant started in interactive mode")
    
    agent = Agent(
        tools=[calculator, resy_api, caldav_calendar],
        system_prompt=get_system_prompt(),
        callback_handler=callback_handler
    )

    
    while True:
        try:
            user_input = input("\nYou: ")
            
            # Check for exit command
            if user_input.lower() in ["exit", "quit", "bye"]:
                render_goodbye_message()
                break
            
            # Process the user input and get response
            logger.info(f"Received user input: {user_input}")
            response = agent(user_input)
            logger.info("Generated response for user")
            print(f"\nAssistant: {response}")
            
        except (KeyboardInterrupt, EOFError):
            logger.info("User interrupted the application")
            render_goodbye_message()
            break
        except Exception as e:
            callback_handler(force_stop=True)  # Stop spinners
            logger.error(f"Error in main loop: {str(e)}")
            print(f"\nError: {str(e)}")

if __name__ == "__main__":
    main()
