from ..api import calendly_integration

def create_appointment(
    event_type_uri: str, 
    start_time: str, 
    patient_name: str, 
    patient_email: str,
    patient_phone: str,
    reason: str
):
    """
    Tool to book the appointment after all details are collected[cite: 108, 135].
    
    Args:
        event_type_uri (str): The URI of the event type.
        start_time (str): The ISO 8601 formatted start time for the appointment.
        patient_name (str): Full name of the patient[cite: 45].
        patient_email (str): Email of the patient[cite: 47].
        patient_phone (str): Phone number of the patient[cite: 46].
        reason (str): The reason for the visit[cite: 48].
    """
    print(f"Tool: create_appointment() called for {patient_name} at {start_time}")
    try:
        confirmation = calendly_integration.book_appointment(
            event_type_uri=event_type_uri,
            start_time=start_time,
            patient_name=patient_name,
            patient_email=patient_email,
            phone_number=patient_phone,
            reason=reason
        )
        
        if confirmation:
            # Return a string or dict for the LLM to process
            return f"Booking confirmed. Details: {confirmation}"
        else:
            return "Failed to book appointment. The slot may have been taken. Please try again."
            
    except Exception as e:
        print(f"Error in create_appointment tool: {e}")
        return f"An error occurred while booking: {e}"