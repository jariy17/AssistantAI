from strands import tool
from datetime import datetime
import logging
import os.path

# Configure logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create logs directory if it doesn't exist
logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(logs_dir, exist_ok=True)

# Create file handler
log_file_path = os.path.join(logs_dir, 'datetime_tool.log')
file_handler = logging.FileHandler(log_file_path)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# Remove any existing handlers and add the file handler
if logger.handlers:
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
logger.addHandler(file_handler)

@tool
def get_current_datetime(format_type: str = "full") -> dict:
    """
    Get the current date and time information.
    
    Args:
        format_type: The type of date/time information to return. Options include:
            - "full": All date and time information (default)
            - "date": Only date information
            - "time": Only time information
            - "day": Only day of week
            - "week": Only week of year
    
    Returns:
        dict: A dictionary containing the requested date and time information
        
    Examples:
        # Get all date and time information
        get_current_datetime()
        
        # Get only the current time
        get_current_datetime("time")
    """
    logger.info(f"Getting current datetime with format_type: {format_type}")
    
    now = datetime.now()
    
    try:
        if format_type == "full":
            result = {
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S"),
                "day_of_week": now.strftime("%A"),
                "week_of_year": now.strftime("%U"),
                "timestamp": now.timestamp()
            }
            logger.info("Returning full datetime information")
            
        elif format_type == "date":
            result = {
                "date": now.strftime("%Y-%m-%d"),
                "year": now.year,
                "month": now.month,
                "day": now.day
            }
            logger.info("Returning date information")
            
        elif format_type == "time":
            result = {
                "time": now.strftime("%H:%M:%S"),
                "hour": now.hour,
                "minute": now.minute,
                "second": now.second
            }
            logger.info("Returning time information")
            
        elif format_type == "day":
            result = {
                "day_of_week": now.strftime("%A"),
                "day_of_week_number": now.weekday() + 1  # 1-7 (Monday-Sunday)
            }
            logger.info("Returning day of week information")
            
        elif format_type == "week":
            result = {
                "week_of_year": now.strftime("%U"),
                "week_number": int(now.strftime("%U"))
            }
            logger.info("Returning week of year information")
            
        else:
            error_msg = f"Invalid format_type: {format_type}. Valid options are: full, date, time, day, week"
            logger.error(error_msg)
            return {"status": "error", "message": error_msg}
        
        return {"status": "success", "data": result}
        
    except Exception as e:
        error_msg = f"An unexpected error occurred: {str(e)}"
        logger.error(error_msg)
        return {"status": "error", "message": error_msg}
