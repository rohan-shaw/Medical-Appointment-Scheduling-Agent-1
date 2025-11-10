from ..api import calendly_integration
from datetime import datetime, timedelta

def get_appointment_types():
    """
    Tool to fetch the available appointment types from Calendly.
    The agent should use this first to understand what services are offered.
    Returns a list of event types with their name, duration, and URI.
    """
    print("Tool: get_appointment_types() called")
    try:
        events = calendly_integration.get_event_types()
        if not events:
            return "No appointment types are currently available."
        
        # Format for the LLM
        return [
            {
                "name": event["name"], 
                "duration": event["duration"], 
                "uri": event["uri"]
            } 
            for event in events
        ]
    except Exception as e:
        print(f"Error in get_appointment_types tool: {e}")
        return "An error occurred while fetching appointment types."

def check_availability(event_type_uri: str, days_to_check: int = 7, preferred_period: str = "any"):
    """
    Tool to check available appointment slots for a specific event type.
    
    Args:
        event_type_uri (str): The specific URI of the event type to check.
        days_to_check (int): How many days from today to check for slots.
        preferred_period (str): "morning" (before 12 PM), "afternoon" (12 PM - 5 PM), 
                                "evening" (after 5 PM), or "any".
    """
    print(f"Tool: check_availability() called with args: {event_type_uri}, {days_to_check}, {preferred_period}")
    
    # Define date range
    start_date = datetime.now().date()
    end_date = start_date + timedelta(days=days_to_check)
    
    try:
        slots = calendly_integration.get_availability(
            event_type_uri, 
            start_date.isoformat(), 
            end_date.isoformat()
        )
        
        if not slots:
            return "No available slots found for the selected criteria."

        # Filter slots based on preferred_period
        filtered_slots = []
        for slot in slots:
            # Parse the ISO 8601 string
            slot_start_time = datetime.fromisoformat(slot["start_time"])
            hour = slot_start_time.hour
            
            if preferred_period == "morning" and hour < 12:
                filtered_slots.append(slot)
            elif preferred_period == "afternoon" and 12 <= hour < 17:
                filtered_slots.append(slot)
            elif preferred_period == "evening" and hour >= 17:
                filtered_slots.append(slot)
            elif preferred_period == "any":
                filtered_slots.append(slot)
        
        if not filtered_slots:
            return f"No {preferred_period} slots found in the next {days_to_check} days."
            
        # Return a limited number of slots as specified
        return filtered_slots[:5] # Return top 5 matching slots

    except Exception as e:
        print(f"Error in check_availability tool: {e}")
        return "An error occurred while checking for availability."