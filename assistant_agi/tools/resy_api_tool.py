from strands import tool
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json
import os
import logging
import os.path
from datetime import datetime
import time

# Configure logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create logs directory if it doesn't exist
logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(logs_dir, exist_ok=True)

# Create file handler
log_file_path = os.path.join(logs_dir, 'resy_api.log')
file_handler = logging.FileHandler(log_file_path)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# Remove any existing handlers and add the file handler
if logger.handlers:
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
logger.addHandler(file_handler)

# Configure retry strategy for HTTP requests
def create_retry_session(
    retries=3,
    backoff_factor=0.5,
    status_forcelist=(500, 502, 503, 504, 429),
    allowed_methods=None
):
    """
    Create a requests session with retry capabilities.
    
    Args:
        retries: Number of retries to perform
        backoff_factor: Backoff factor between retries (sleep time = backoff_factor * (2 ** retry_number))
        status_forcelist: HTTP status codes that should trigger a retry
        allowed_methods: HTTP methods that should be retried
        
    Returns:
        requests.Session: Session with retry capabilities
    """
    if allowed_methods is None:
        allowed_methods = ["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST"]
        
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods=allowed_methods,
    )
    
    adapter = HTTPAdapter(max_retries=retry)
    session = requests.Session()
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session

# Create a session with retry capabilities
http_session = create_retry_session()

# Create a session with retry capabilities
http_session = create_retry_session()

@tool
def resy_api(
    action: str,
    latitude: float = None,
    longitude: float = None,
    query: str = None,
    party_size: int = None,
    date: str = None,
    per_page: int = None,
    venue_id: str = None,
    config_id: str = None,
    time: str = None,
    book_token: str = None,
    payment_method_id: str = None,
    **kwargs
) -> str:
    """
    Interface with the Resy API for restaurant reservations.
    
    Args:
        action: The API action to perform. Options include:
            - "search": Search for restaurants
            - "availability": Check availability for a specific restaurant
            - "reserve": Make a reservation
            - "details": Get details about a specific restaurant
            - "reservation_details": Get details about a specific reservation
            - "profile": Get user profile information
            - "user": Get user payment methods and other information
        latitude: Latitude coordinate for location-based search
        longitude: Longitude coordinate for location-based search
        query: Search query for restaurant name or cuisine
        party_size: Number of people in the party
        date: Reservation date in YYYY-MM-DD format
        per_page: Number of results per page
        venue_id: The Resy venue ID
        config_id: The configuration ID for the reservation
        time: Reservation time in HH:MM format
        book_token: Token required for making a reservation
    
    Required arguments for each action:
        - search:
            - query (required)
            - latitude (required)
            - longitude (required)
            - party_size (required)
            - date (required)
            - per_page (required)
        
        - availability:
            - venue_id (required)
            - party_size (required)
            - date (required)
        
        - details:
            - venue_id (required)
        
        - reservation_details:
            - config_id (required)
            - date (required)
            - party_size (required)
        
        - reserve:
            - book_token (required)
            - payment_method_id (required)
            
        - user:
            - No additional parameters required
            - Note: RESY_AUTH_TOKEN environment variable must be set
    
    Returns:
        str: JSON response from the Resy API
        
    Examples:
        # Search for restaurants with a query for 2 people
        resy_api("search", query="Italian", party_size=2, date="2023-07-15", latitude=40.734, longitude=-74.0712, per_page=5)
        
        # Check availability for a specific restaurant
        resy_api("availability", venue_id="123", party_size=2, date="2023-07-15")
        
        # Make a reservation
        resy_api("reserve", book_token="abc123xyz", payment_method_id="456")
        
        # Get details about a restaurant
        resy_api("details", venue_id="123")
        
        # Get details about a specific reservation
        resy_api("reservation_details", config_id="456", date="2023-07-15", party_size=2)
        
        # Get user payment methods and other information
        resy_api("user")
        
    Complete booking flow example:
        # Step 1: Check availability for a restaurant
        availability_response = resy_api(
            action="availability",
            venue_id="123456",
            party_size=2,
            date="2023-07-15"
        )
        
        # Step 2: Extract a config_id from the availability response which is under config.token ( ex: rgs://resy/43111/2446464/3/2025-06-08/2025-06-08/12:00:00/2/Dining Room)
        # and use it to get reservation details
        config_id = "extract_config_id_from_availability_response"
        details_response = resy_api(
            action="reservation_details",
            config_id=config_id,
            date="2023-07-15",
            party_size=2
        )
        
        # Step 3: Get user payment methods
        user_response = resy_api(action="user")
        
        # Step 4: Display payment methods to the user and ask which one to use
        # Example: "You have the following payment methods available:
        # 1. Visa ending in 1234
        # 2. Mastercard ending in 5678
        # Which payment method would you like to use?"
        # User selects payment method 1
        payment_method_id = "selected_payment_method_id_from_user_response"
        
        # Step 5: Extract the book_token from the details response
        # and use it with the selected payment method to make the reservation
        book_token = "extract_book_token_from_details_response"
        reservation_response = resy_api(
            action="reserve",
            book_token=book_token,
            payment_method_id=payment_method_id
        )
    """
    logger.info(f"Resy API called with action: {action}")
    
    # Log parameters in a more structured way
    logger.info("Parameters received:")
    if latitude is not None: logger.info(f"  - latitude: {latitude}")
    if longitude is not None: logger.info(f"  - longitude: {longitude}")
    if query is not None: logger.info(f"  - query: {query}")
    if party_size is not None: logger.info(f"  - party_size: {party_size}")
    if date is not None: logger.info(f"  - date: {date}")
    if per_page is not None: logger.info(f"  - per_page: {per_page}")
    if venue_id is not None: logger.info(f"  - venue_id: {venue_id}")
    if config_id is not None: logger.info(f"  - config_id: {config_id}")
    if time is not None: logger.info(f"  - time: {time}")
    if book_token is not None: logger.info(f"  - book_token: {book_token}")
    if payment_method_id is not None: logger.info(f"  - payment_method_id: {payment_method_id}")
    
    api_key = os.environ.get("RESY_API_KEY")
    auth_token = os.environ.get("RESY_AUTH_TOKEN")
    
    if not api_key:
        logger.error("RESY_API_KEY environment variable not set")
        return {"status": "error", "message": "RESY_API_KEY environment variable not set"}
    
    headers = {
        "Authorization": f"ResyAPI api_key=\"{api_key}\"",
        "Content-Type": "application/json",
        "User-Agent": "AssistantAGI/0.1.0 (Python/Requests)"
    }
    
    if auth_token:
        headers["x-resy-auth-token"] = auth_token
        logger.debug("Using auth token from environment")
    else:
        logger.warning("No auth token provided, some operations may be limited")
    
    base_url = "https://api.resy.com/3"
    
    try:
        if action == "search":
            # Check required parameters for search
            if latitude is None:
                logger.error("latitude is required for search")
                return {"status": "error", "message": "latitude is required for search"}
                
            if longitude is None:
                logger.error("longitude is required for search")
                return {"status": "error", "message": "longitude is required for search"}
                
            if query is None:
                logger.error("query is required for search")
                return {"status": "error", "message": "query is required for search"}
                
            if party_size is None:
                logger.error("party_size is required for search")
                return {"status": "error", "message": "party_size is required for search"}
                
            if date is None:
                logger.error("date is required for search")
                return {"status": "error", "message": "date is required for search"}
                
            if per_page is None:
                logger.error("per_page is required for search")
                return {"status": "error", "message": "per_page is required for search"}
            
            url = f"{base_url}/venuesearch/search"
            payload = {
                    "geo": {
                        "latitude": f"{latitude}",
                        "longitude": longitude
                    },
                    "highlight": {
                        "pre_tag": "<b>",
                        "post_tag": "</b>"
                    },
                    "per_page": per_page,
                    "query": query,
                    "slot_filter": {
                        "day": date,
                        "party_size": party_size
                    },
                    "types": ["venue", "cuisine"]
                }
                
            logger.info(f"Searching restaurants with query '{query}' for {party_size} people on {date}, jsonpayload: {payload}")
            try:
                response = http_session.post(url, headers=headers, json=payload, timeout=10)
                logger.info(f"Search request completed with status code: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Search request failed after retries: {str(e)}")
                return {"status": "error", "message": f"API request failed after retries: {str(e)}"}
        elif action == "availability":
            # Check required parameters for availability
            if venue_id is None:
                logger.error("venue_id is required for availability check")
                return {"status": "error", "message": "venue_id is required for availability check"}
                
            if party_size is None:
                logger.error("party_size is required for availability check")
                return {"status": "error", "message": "party_size is required for availability check"}
                
            if date is None:
                logger.error("date is required for availability check")
                return {"status": "error", "message": "date is required for availability check"}
            
            # Use provided values
            size = party_size
            day = date 
                
            url = f"{base_url.replace('/3', '/4')}/find"
            params = {
                "lat": "0",
                "long": "0",
                "day": day,
                "party_size": str(size),
                "venue_id": str(venue_id)
            }
            
            logger.info(f"Checking availability for venue {venue_id} for {size} people on {day}")
            try:
                response = http_session.get(url, headers=headers, params=params, timeout=10)
                logger.info(f"Availability request completed with status code: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Availability request failed after retries: {str(e)}")
                return {"status": "error", "message": f"API request failed after retries: {str(e)}"}
        
        elif action == "details":
            # Check required parameters for details
            if venue_id is None:
                logger.error("venue_id is required for venue details")
                return {"status": "error", "message": "venue_id is required for venue details"}
                
            url = f"{base_url}/venue/{venue_id}/details"
            logger.info(f"Getting details for venue {venue_id}")
            try:
                response = http_session.get(url, headers=headers, timeout=10)
                logger.info(f"Details request completed with status code: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Details request failed after retries: {str(e)}")
                return {"status": "error", "message": f"API request failed after retries: {str(e)}"}
        
        elif action == "reservation_details":
            # Check required parameters for reservation details
            if config_id is None:
                logger.error("config_id is required for reservation details")
                return {"status": "error", "message": "config_id is required for reservation details"}
                
            if date is None:
                logger.error("date is required for reservation details")
                return {"status": "error", "message": "date is required for reservation details"}
                
            if party_size is None:
                logger.error("party_size is required for reservation details")
                return {"status": "error", "message": "party_size is required for reservation details"}
            
            size = party_size
            
            url = f"{base_url}/details"
            params = {
                "config_id": config_id,
                "day": date,
                "party_size": str(size)
            }
            
            logger.info(f"Getting reservation details for config_id {config_id} on {date} for {size} people")
            try:
                response = http_session.get(url, headers=headers, params=params, timeout=10)
                logger.info(f"Reservation details request completed with status code: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Reservation details request failed after retries: {str(e)}")
                return {"status": "error", "message": f"API request failed after retries: {str(e)}"}
        
        elif action == "user":
            url = f"{base_url.replace('/3', '/2')}/user"
            logger.info("Getting user payment methods and information")
            try:
                response = http_session.get(url, headers=headers, timeout=10)
                logger.info(f"User info request completed with status code: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.error(f"User info request failed after retries: {str(e)}")
                return {"status": "error", "message": f"API request failed after retries: {str(e)}"}
        
        elif action == "reserve":
            # Check required parameters for reserve
            if book_token is None:
                logger.error("book_token is required for reservation")
                return {"status": "error", "message": "book_token is required for reservation"}
                
            if payment_method_id is None:
                logger.error("payment_method_id is required for reservation")
                return {"status": "error", "message": "payment_method_id is required for reservation"}
            
            url = f"{base_url}/book"
            
            # Use form-encoded data instead of JSON
            data = {
                "book_token": book_token,
                "struct_payment_method": json.dumps({"id": payment_method_id})
            }
            
            # Update headers for this specific request
            reserve_headers = headers.copy()
            reserve_headers.update({
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": "https://widgets.resy.com",
                "Referer": "https://widgets.resy.com/"
            })
            
            logger.info(f"Making reservation with book_token {book_token} and payment method {payment_method_id}")
            try:
                response = http_session.post(url, headers=reserve_headers, data=data, timeout=10)
                logger.info(f"Reservation request completed with status code: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Reservation request failed after retries: {str(e)}")
                return {"status": "error", "message": f"API request failed after retries: {str(e)}"}
        
        else:
            error_msg = f"Unknown action '{action}'. Valid actions are: search, availability, details, reservation_details, profile, reserve"
            logger.error(error_msg)
            return {"status": "error", "message": error_msg}
        
        # Handle response
        try:
            response.raise_for_status()
            logger.info(f"Successfully completed {action} request")
            return response.json()
        except requests.exceptions.HTTPError as e:
            error_msg = f"API returned error status: {e}"
            logger.error(error_msg)
            try:
                error_content = response.json()
                logger.error(f"Error response content: {error_content}")
                return {"status": "error", "message": error_msg, "details": error_content}
            except json.JSONDecodeError:
                logger.error(f"Error response content (not JSON): {response.text}")
                return {"status": "error", "message": error_msg, "details": response.text}
        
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