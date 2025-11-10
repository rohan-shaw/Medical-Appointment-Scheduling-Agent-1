from pydantic import BaseModel, EmailStr
from typing import List, Optional

class ChatInput(BaseModel):
    """
    Schema for the input from the user in the chat interface.
    """
    message: str
    session_id: str = "default-session"

class ChatOutput(BaseModel):
    """
    Schema for the output from the agent to the chat interface.
    """
    response: str
    session_id: str

# --- Calendly Schemas ---

class CalendlyEventType(BaseModel):
    """
    Simplified schema for a Calendly Event Type.
    """
    uri: str
    name: str
    duration: int # Duration in minutes
    slug: str

class CalendlyAvailabilitySlot(BaseModel):
    """
    Schema for an available time slot from Calendly.
    """
    start_time: str
    end_time: str

class PatientDetails(BaseModel):
    """
    Schema for collecting patient information [cite: 45-47].
    """
    name: str
    email: EmailStr
    phone: str
    reason_for_visit: Optional[str] = None

class BookingRequest(BaseModel):
    """
    Schema for the data needed to finalize a booking.
    """
    event_type_uri: str
    start_time: str # The start_time from an availability slot
    patient_details: PatientDetails

class BookingConfirmation(BaseModel):
    """
    Schema for the confirmation details sent back to the user [cite: 51, 151-154].
    """
    booking_id: str
    status: str
    confirmation_code: str
    start_time: str
    end_time: str
    patient_name: str
    patient_email: str