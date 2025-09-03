from strands import tool
import caldav
import datetime
import os
import logging
import os.path
from typing import List, Dict, Any, Optional

# Configure logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create logs directory if it doesn't exist
logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(logs_dir, exist_ok=True)

# Create file handler
log_file_path = os.path.join(logs_dir, 'caldav.log')
file_handler = logging.FileHandler(log_file_path)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# Remove any existing handlers and add the file handler
if logger.handlers:
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
logger.addHandler(file_handler)

@tool
def caldav_calendar(
    action: str,
    start_date: str = None,
    end_date: str = None,
    summary: str = None,
    description: str = None,
    location: str = None,
    calendar_name: str = None,
    event_id: str = None,
    **kwargs
) -> str:
    """
    Interface with a CalDAV server to access and manage calendar events.
    
    Args:
        action: The action to perform. Options include:
            - "list_calendars": List all available calendars
            - "list_events": List events in a specific calendar
            - "get_event": Get details of a specific event
            - "create_event": Create a new event
            - "update_event": Update an existing event
            - "delete_event": Delete an event
        start_date: Start date for events (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
        end_date: End date for events (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
        summary: Event title/summary
        description: Event description
        location: Event location
        calendar_name: Name of the calendar to use
        event_id: ID of a specific event
    
    Required arguments for each action:
        - list_calendars:
            - No additional parameters required
        
        - list_events:
            - calendar_name (required)
            - start_date (required)
            - end_date (required)
        
        - get_event:
            - calendar_name (required)
            - event_id (required)
        
        - create_event:
            - calendar_name (required)
            - summary (required)
            - start_date (required)
            - end_date (required)
            - description (optional)
            - location (optional)
        
        - update_event:
            - calendar_name (required)
            - event_id (required)
            - summary (optional)
            - start_date (optional)
            - end_date (optional)
            - description (optional)
            - location (optional)
        
        - delete_event:
            - calendar_name (required)
            - event_id (required)
    
    Returns:
        str: JSON response with the requested calendar information or operation status
    
    Examples:
        # List all available calendars
        caldav_calendar("list_calendars")
        
        # List events in a calendar for a specific date range
        caldav_calendar("list_events", calendar_name="Personal", start_date="2023-07-01", end_date="2023-07-31")
        
        # Get details of a specific event
        caldav_calendar("get_event", calendar_name="Work", event_id="event123")
        
        # Create a new event
        caldav_calendar("create_event", calendar_name="Personal", summary="Doctor Appointment", 
                       start_date="2023-07-15T10:00:00", end_date="2023-07-15T11:00:00", 
                       description="Annual checkup", location="Medical Center")
        
        # Update an existing event
        caldav_calendar("update_event", calendar_name="Work", event_id="event123", 
                       summary="Updated Meeting", location="Conference Room B")
        
        # Delete an event
        caldav_calendar("delete_event", calendar_name="Personal", event_id="event456")
    """
    logger.info(f"CalDAV calendar tool called with action: {action}")
    
    # Log parameters
    logger.info("Parameters received:")
    if start_date is not None: logger.info(f"  - start_date: {start_date}")
    if end_date is not None: logger.info(f"  - end_date: {end_date}")
    if summary is not None: logger.info(f"  - summary: {summary}")
    if description is not None: logger.info(f"  - description: {description}")
    if location is not None: logger.info(f"  - location: {location}")
    if calendar_name is not None: logger.info(f"  - calendar_name: {calendar_name}")
    if event_id is not None: logger.info(f"  - event_id: {event_id}")
    
    # Get CalDAV connection details from environment variables
    caldav_url = os.environ.get("CALDAV_URL")
    caldav_username = os.environ.get("CALDAV_USERNAME")
    caldav_password = os.environ.get("CALDAV_PASSWORD")
    
    # Check if required environment variables are set
    if not caldav_url:
        logger.error("CALDAV_URL environment variable not set")
        return {"status": "error", "message": "CALDAV_URL environment variable not set"}
    
    if not caldav_username:
        logger.error("CALDAV_USERNAME environment variable not set")
        return {"status": "error", "message": "CALDAV_USERNAME environment variable not set"}
    
    if not caldav_password:
        logger.error("CALDAV_PASSWORD environment variable not set")
        return {"status": "error", "message": "CALDAV_PASSWORD environment variable not set"}
    
    try:
        # Connect to the CalDAV server
        client = caldav.DAVClient(
            url=caldav_url,
            username=caldav_username,
            password=caldav_password
        )
        
        # Get the principal
        principal = client.principal()
        
        if action == "list_calendars":
            # List all calendars
            calendars = principal.calendars()
            calendar_list = []
            
            for calendar in calendars:
                calendar_list.append({
                    "name": calendar.name,
                    "url": calendar.url,
                    "id": calendar.id
                })
            
            logger.info(f"Found {len(calendar_list)} calendars")
            return {"status": "success", "calendars": calendar_list}
        
        elif action == "list_events":
            # Check required parameters
            if calendar_name is None:
                logger.error("calendar_name is required for list_events")
                return {"status": "error", "message": "calendar_name is required for list_events"}
            
            if start_date is None:
                logger.error("start_date is required for list_events")
                return {"status": "error", "message": "start_date is required for list_events"}
            
            if end_date is None:
                logger.error("end_date is required for list_events")
                return {"status": "error", "message": "end_date is required for list_events"}
            
            # Find the specified calendar
            calendars = principal.calendars()
            target_calendar = None
            
            for calendar in calendars:
                if calendar.name == calendar_name:
                    target_calendar = calendar
                    break
            
            if not target_calendar:
                logger.error(f"Calendar '{calendar_name}' not found")
                return {"status": "error", "message": f"Calendar '{calendar_name}' not found"}
            
            # Parse date strings to datetime objects
            try:
                if "T" in start_date:
                    start = datetime.datetime.fromisoformat(start_date)
                else:
                    start = datetime.datetime.fromisoformat(f"{start_date}T00:00:00")
                
                if "T" in end_date:
                    end = datetime.datetime.fromisoformat(end_date)
                else:
                    end = datetime.datetime.fromisoformat(f"{end_date}T23:59:59")
            except ValueError as e:
                logger.error(f"Invalid date format: {str(e)}")
                return {"status": "error", "message": f"Invalid date format: {str(e)}"}
            
            # Get events in the specified date range
            events = target_calendar.date_search(start=start, end=end)
            event_list = []
            
            for event in events:
                event_data = event.data
                event_list.append({
                    "id": event.id,
                    "url": event.url,
                    "data": event_data
                })
            
            logger.info(f"Found {len(event_list)} events in calendar '{calendar_name}'")
            return {"status": "success", "events": event_list}
        
        elif action == "get_event":
            # Check required parameters
            if calendar_name is None:
                logger.error("calendar_name is required for get_event")
                return {"status": "error", "message": "calendar_name is required for get_event"}
            
            if event_id is None:
                logger.error("event_id is required for get_event")
                return {"status": "error", "message": "event_id is required for get_event"}
            
            # Find the specified calendar
            calendars = principal.calendars()
            target_calendar = None
            
            for calendar in calendars:
                if calendar.name == calendar_name:
                    target_calendar = calendar
                    break
            
            if not target_calendar:
                logger.error(f"Calendar '{calendar_name}' not found")
                return {"status": "error", "message": f"Calendar '{calendar_name}' not found"}
            
            # Get the specified event
            try:
                event = target_calendar.event(event_id)
                event_data = event.data
                
                logger.info(f"Retrieved event '{event_id}' from calendar '{calendar_name}'")
                return {"status": "success", "event": {"id": event.id, "url": event.url, "data": event_data}}
            except Exception as e:
                logger.error(f"Error retrieving event: {str(e)}")
                return {"status": "error", "message": f"Error retrieving event: {str(e)}"}
        
        elif action == "create_event":
            # Check required parameters
            if calendar_name is None:
                logger.error("calendar_name is required for create_event")
                return {"status": "error", "message": "calendar_name is required for create_event"}
            
            if summary is None:
                logger.error("summary is required for create_event")
                return {"status": "error", "message": "summary is required for create_event"}
            
            if start_date is None:
                logger.error("start_date is required for create_event")
                return {"status": "error", "message": "start_date is required for create_event"}
            
            if end_date is None:
                logger.error("end_date is required for create_event")
                return {"status": "error", "message": "end_date is required for create_event"}
            
            # Find the specified calendar
            calendars = principal.calendars()
            target_calendar = None
            
            for calendar in calendars:
                if calendar.name == calendar_name:
                    target_calendar = calendar
                    break
            
            if not target_calendar:
                logger.error(f"Calendar '{calendar_name}' not found")
                return {"status": "error", "message": f"Calendar '{calendar_name}' not found"}
            
            # Create iCalendar event
            ical_data = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//AssistantAGI//CalDAV Tool//EN
BEGIN:VEVENT
SUMMARY:{summary}
DTSTART:{start_date.replace('-', '').replace(':', '').replace('T', '')}
DTEND:{end_date.replace('-', '').replace(':', '').replace('T', '')}"""
            
            if description:
                ical_data += f"\nDESCRIPTION:{description}"
            
            if location:
                ical_data += f"\nLOCATION:{location}"
            
            ical_data += "\nEND:VEVENT\nEND:VCALENDAR"
            
            # Add the event to the calendar
            try:
                event = target_calendar.add_event(ical_data)
                logger.info(f"Created event in calendar '{calendar_name}'")
                return {"status": "success", "event_id": event.id, "message": "Event created successfully"}
            except Exception as e:
                logger.error(f"Error creating event: {str(e)}")
                return {"status": "error", "message": f"Error creating event: {str(e)}"}
        
        elif action == "update_event":
            # Check required parameters
            if calendar_name is None:
                logger.error("calendar_name is required for update_event")
                return {"status": "error", "message": "calendar_name is required for update_event"}
            
            if event_id is None:
                logger.error("event_id is required for update_event")
                return {"status": "error", "message": "event_id is required for update_event"}
            
            # Find the specified calendar
            calendars = principal.calendars()
            target_calendar = None
            
            for calendar in calendars:
                if calendar.name == calendar_name:
                    target_calendar = calendar
                    break
            
            if not target_calendar:
                logger.error(f"Calendar '{calendar_name}' not found")
                return {"status": "error", "message": f"Calendar '{calendar_name}' not found"}
            
            # Get the specified event
            try:
                event = target_calendar.event(event_id)
                event_data = event.data
                
                # Update the event properties
                # This is a simplified approach - in a real implementation,
                # you would parse the iCalendar data and update it properly
                if summary:
                    event_data = event_data.replace("SUMMARY:", f"SUMMARY:{summary}")
                
                if start_date:
                    formatted_start = start_date.replace('-', '').replace(':', '').replace('T', '')
                    event_data = event_data.replace("DTSTART:", f"DTSTART:{formatted_start}")
                
                if end_date:
                    formatted_end = end_date.replace('-', '').replace(':', '').replace('T', '')
                    event_data = event_data.replace("DTEND:", f"DTEND:{formatted_end}")
                
                if description:
                    if "DESCRIPTION:" in event_data:
                        event_data = event_data.replace("DESCRIPTION:", f"DESCRIPTION:{description}")
                    else:
                        event_data = event_data.replace("END:VEVENT", f"DESCRIPTION:{description}\nEND:VEVENT")
                
                if location:
                    if "LOCATION:" in event_data:
                        event_data = event_data.replace("LOCATION:", f"LOCATION:{location}")
                    else:
                        event_data = event_data.replace("END:VEVENT", f"LOCATION:{location}\nEND:VEVENT")
                
                # Save the updated event
                event.data = event_data
                logger.info(f"Updated event '{event_id}' in calendar '{calendar_name}'")
                return {"status": "success", "message": "Event updated successfully"}
            except Exception as e:
                logger.error(f"Error updating event: {str(e)}")
                return {"status": "error", "message": f"Error updating event: {str(e)}"}
        
        elif action == "delete_event":
            # Check required parameters
            if calendar_name is None:
                logger.error("calendar_name is required for delete_event")
                return {"status": "error", "message": "calendar_name is required for delete_event"}
            
            if event_id is None:
                logger.error("event_id is required for delete_event")
                return {"status": "error", "message": "event_id is required for delete_event"}
            
            # Find the specified calendar
            calendars = principal.calendars()
            target_calendar = None
            
            for calendar in calendars:
                if calendar.name == calendar_name:
                    target_calendar = calendar
                    break
            
            if not target_calendar:
                logger.error(f"Calendar '{calendar_name}' not found")
                return {"status": "error", "message": f"Calendar '{calendar_name}' not found"}
            
            # Delete the specified event
            try:
                event = target_calendar.event(event_id)
                event.delete()
                logger.info(f"Deleted event '{event_id}' from calendar '{calendar_name}'")
                return {"status": "success", "message": "Event deleted successfully"}
            except Exception as e:
                logger.error(f"Error deleting event: {str(e)}")
                return {"status": "error", "message": f"Error deleting event: {str(e)}"}
        
        else:
            error_msg = f"Unknown action '{action}'. Valid actions are: list_calendars, list_events, get_event, create_event, update_event, delete_event"
            logger.error(error_msg)
            return {"status": "error", "message": error_msg}
    
    except Exception as e:
        error_msg = f"An unexpected error occurred: {str(e)}"
        logger.error(error_msg)
        return {"status": "error", "message": error_msg}
