import smtplib
from email.message import EmailMessage

def send_status_email(receiver_email, status, booking_id, resource_name, time_slot):
    """
    Sends a professional confirmation email for booking updates.
    """
    SENDER_EMAIL = "ssc.shumaila.191279@gmail.com"
    SENDER_PASS = "evjd hoxh gpiq qqhd"

    msg = EmailMessage()
    
    # Subject line based on status
    msg['Subject'] = f"SmartCampus Update: Booking #{booking_id} {status.upper()}"
    msg['From'] = SENDER_EMAIL
    msg['To'] = receiver_email

    # Email Content
    body = f"""
    Hello,

    This is an automated update from the SmartCampus Management System.

    Your booking request for {resource_name} (ID: {booking_id}) has been {status.upper()}.

    DETAILS:
    -----------------------------------------
    Booking ID: {booking_id}
    Resource:   {resource_name}
    Time Slot:  {time_slot}
    Status:     {status.upper()}
    -----------------------------------------

    If you have any questions, please contact the Campus Admin.

    Regards,
    SmartCampus Team
    """
    msg.set_content(body)

    try:
        # Connect to Gmail's Secure Server
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASS)
            server.send_message(msg)
        print(f"Email successfully sent to {receiver_email}")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False