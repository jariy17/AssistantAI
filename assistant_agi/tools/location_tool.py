from strands import tool
import requests
import logging
import os.path
import json

# Configure logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create logs directory if it doesn't exist
logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(logs_dir, exist_ok=True)

# Create file handler
log_file_path = os.path.join(logs_dir, 'location_tool.log')
file_handler = logging.FileHandler(log_file_path)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# Remove any existing handlers and add the file handler
if logger.handlers:
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
logger.addHandler(file_handler)

@tool
def get_current_location(ip_address: str = None) -> dict:
    """
    Get the current location based on IP address.
    
    Args:
        ip_address: Optional IP address to look up. If not provided, uses the current public IP.
    
    Returns:
        dict: A dictionary containing location information including:
            - city: The city name
            - region: The region/state name
            - country: The country name
            - latitude: The latitude coordinate
            - longitude: The longitude coordinate
            - ip: The IP address used for the lookup
            
    Examples:
        # Get location based on current IP
        get_current_location()
        
        # Get location for a specific IP
        get_current_location("8.8.8.8")
    """
    try:
        logger.info(f"Getting location information for IP: {ip_address if ip_address else 'current'}")
        
        # If no IP provided, get the current public IP
        if not ip_address:
            try:
                ip_response = requests.get('https://api.ipify.org?format=json', timeout=5)
                ip_response.raise_for_status()
                ip_address = ip_response.json().get('ip')
                logger.info(f"Detected current public IP: {ip_address}")
            except Exception as e:
                error_msg = f"Failed to get current public IP: {str(e)}"
                logger.error(error_msg)
                return {"status": "error", "message": error_msg}
        
        # Use IP-API for geolocation
        url = f"http://ip-api.com/json/{ip_address}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == 'success':
            location_data = {
                "city": data.get('city'),
                "region": data.get('regionName'),
                "country": data.get('country'),
                "latitude": data.get('lat'),
                "longitude": data.get('lon'),
                "ip": ip_address,
                "timezone": data.get('timezone'),
                "isp": data.get('isp')
            }
            logger.info(f"Successfully retrieved location: {location_data['city']}, {location_data['region']}, {location_data['country']}")
            return {"status": "success", "data": location_data}
        else:
            error_msg = f"Location lookup failed with status: {data.get('status', 'unknown')}"
            logger.error(error_msg)
            return {"status": "error", "message": error_msg}
            
    except requests.exceptions.RequestException as e:
        error_msg = f"API request failed: {str(e)}"
        logger.error(error_msg)
        return {"status": "error", "message": error_msg}
        
    except json.JSONDecodeError:
        error_msg = "Failed to parse API response"
        logger.error(error_msg)
        return {"status": "error", "message": error_msg}
        
    except Exception as e:
        error_msg = f"An unexpected error occurred: {str(e)}"
        logger.error(error_msg)
        return {"status": "error", "message": error_msg}
