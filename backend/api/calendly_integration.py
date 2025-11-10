import requests
from requests.exceptions import RequestException
import os
from dotenv import load_dotenv
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

CALENDLY_API_KEY = os.getenv("CALENDLY_API_KEY")
CALENDLY_API_BASE_URL = "https://api.calendly.com"

# Standard headers for all Calendly requests
HEADERS = {
    "Authorization": f"Bearer {CALENDLY_API_KEY}",
    "Content-Type": "application/json"
}

def get_user_info() -> Dict[str, Any]:
    """
    Fetches the current authenticated user's info, primarily to get the user URI.
    """
    try:
        response = requests.get(f"{CALENDLY_API_BASE_URL}/users/me", headers=HEADERS)
        response.raise_for_status() # Raises HTTPError for bad responses (4xx or 5xx)
        return response.json()
    except RequestException as e:
        print(f"Error fetching user info from Calendly: {e}")
        return {}

# We store the user URI globally once fetched
USER_INFO = get_user_info()
USER_URI = USER_INFO.get("resource", {}).get("uri", "")

def get_event_types() -> List[Dict[str, Any]]:
    """
    Fetches all available event types for the user[cite: 107].
    """
    if not USER_URI:
        print("Error: Calendly User URI not found. Check API key.")
        return []

    try:
        url = f"{CALENDLY_API_BASE_URL}/event_types"
        params = {"user": USER_URI, "active": "true"}
        
        response = requests.get(url, headers=HEADERS, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # We only need specific fields, matching our schemas
        event_types = [
            {
                "uri": event["uri"],
                "name": event["name"],
                # The assessment specifies durations [cite: 28-31], 
                # but real Calendly events have their own.
                # We'll use the duration from Calendly's 'kind_duration' or 'duration'
                "duration": event.get("duration", event.get("kind_duration", 30)),
                "slug": event["slug"]
            }
            for event in data.get("collection", [])
        ]
        return event_types
        
    except RequestException as e:
        print(f"Error fetching event types from Calendly: {e}")
        return []

def get_availability(
    event_type_uri: str, 
    start_date: str, 
    end_date: str
) -> List[Dict[str, str]]:
    """
    Gets available time slots for a specific event type within a date range[cite: 108].
    
    Args:
        event_type_uri: The URI of the event type.
        start_date: Start date in "YYYY-MM-DD" format.
        end_date: End date in "YYYY-MM-DD" format.
    """
    try:
        url = f"{CALENDLY_API_BASE_URL}/availability/event_type/{event_type_uri.split('/')[-1]}"
        
        params = {
            "start_time": f"{start_date}T00:00:00Z",
            "end_time": f"{end_date}T23:59:59Z",
        }
        
        response = requests.get(url, headers=HEADERS, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Parse the 'availability' list from the response
        available_slots = []
        for slot in data.get("availability", []):
            if slot.get("status") == "available":
                available_slots.append({
                    "start_time": slot["start_time"],
                    "end_time": slot["end_time"],
                })
        
        return available_slots

    except RequestException as e:
        print(f"Error fetching availability from Calendly: {e}")
        return []

def book_appointment(
    event_type_uri: str, 
    start_time: str, 
    patient_name: str, 
    patient_email: str,
    phone_number: str,
    reason: str = ""
) -> Optional[Dict[str, Any]]:
    """
    Creates a new scheduled event (books an appointment)[cite: 108].
    """
    try:
        url = f"{CALENDLY_API_BASE_URL}/scheduled_events"
        
        # Calendly's booking API requires invitee details
        payload = {
            "event_type": event_type_uri,
            "start_time": start_time,
            "invitees": [
                {
                    "name": patient_name,
                    "email": patient_email,
                    # Calendly often uses 'location' for phone. Check API docs.
                    # For simplicity, we'll pass it as a custom answer if possible
                    # or just rely on name/email.
                    # Let's add a custom question answer for phone and reason
                    "questions_and_answers": [
                        {
                            "question": "Phone Number",
                            "answer": phone_number
                        },
                        {
                            "question": "Reason for Visit",
                            "answer": reason
                        }
                    ]
                }
            ]
        }
        
        response = requests.post(url, headers=HEADERS, json=payload)
        response.raise_for_status()
        
        data = response.json()
        booking_resource = data.get("resource", {})
        
        # Construct a confirmation object
        confirmation = {
            "booking_id": booking_resource.get("uri"),
            "status": booking_resource.get("status"),
            "start_time": booking_resource.get("start_time"),
            "end_time": booking_resource.get("end_time"),
            # Create a simple confirmation code from the URI
            "confirmation_code": booking_resource.get("uri", "").split('/')[-1][:8].upper(),
            "patient_name": patient_name,
            "patient_email": patient_email
        }
        return confirmation

    except RequestException as e:
        print(f"Error booking appointment via Calendly: {e}")
        print(f"Response body: {e.response.text if e.response else 'No response'}")
        return None