import os
from utils.logger import log_info, log_error
from database.auth_helpers import get_users_with_notifications, log_alert

twilio_client = None
sendgrid_client = None

def init_twilio():
    global twilio_client
    try:
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        
        if account_sid and auth_token:
            from twilio.rest import Client
            twilio_client = Client(account_sid, auth_token)
            log_info("Twilio client initialized successfully")
            return True
        else:
            log_info("Twilio credentials not found, SMS notifications disabled")
            return False
    except Exception as e:
        log_error(f"Error initializing Twilio: {str(e)}")
        return False

def send_sms_alert(plate_number, status, detection_id=None):
    try:
        if not twilio_client:
            log_info("Twilio not configured, skipping SMS alert")
            return False
        
        from_number = os.getenv('TWILIO_PHONE_NUMBER')
        if not from_number:
            log_error("TWILIO_PHONE_NUMBER not configured")
            return False
        
        users = get_users_with_notifications('sms')
        
        if not users:
            log_info("No users configured for SMS notifications")
            return False
        
        message_text = f"🚗 Vehicle Alert: {status} vehicle detected - Plate: {plate_number}"
        
        sent_count = 0
        for user in users:
            try:
                message = twilio_client.messages.create(
                    body=message_text,
                    from_=from_number,
                    to=user.phone
                )
                log_info(f"SMS sent to {user.phone}: {message.sid}")
                if detection_id:
                    log_alert(detection_id, 'sms', user.phone, message_text, 'sent')
                sent_count += 1
            except Exception as e:
                log_error(f"Error sending SMS to {user.phone}: {str(e)}")
                if detection_id:
                    log_alert(detection_id, 'sms', user.phone, message_text, 'failed')
        
        return sent_count > 0
    except Exception as e:
        log_error(f"Error in send_sms_alert: {str(e)}")
        return False

def send_email_alert(plate_number, status, detection_id=None):
    try:
        users = get_users_with_notifications('email')
        
        if not users:
            log_info("No users configured for email notifications")
            return False
        
        subject = f"Vehicle Detection Alert - {status}"
        message_text = f"""
        Vehicle Detection Alert
        
        Plate Number: {plate_number}
        Status: {status}
        Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        This is an automated alert from the Vehicle Identification System.
        """
        
        log_info(f"Email alert prepared for {len(users)} recipients")
        
        for user in users:
            if detection_id:
                log_alert(detection_id, 'email', user.email, message_text, 'queued')
        
        log_info(f"Email alerts logged for plate {plate_number}")
        return True
    except Exception as e:
        log_error(f"Error in send_email_alert: {str(e)}")
        return False

def send_visitor_alert(plate_number, detection_id=None):
    sms_sent = send_sms_alert(plate_number, "Visitor", detection_id)
    email_sent = send_email_alert(plate_number, "Visitor", detection_id)
    
    return sms_sent or email_sent

def send_unknown_alert(plate_number, detection_id=None):
    sms_sent = send_sms_alert(plate_number, "Unknown/Unauthorized", detection_id)
    email_sent = send_email_alert(plate_number, "Unknown/Unauthorized", detection_id)
    
    return sms_sent or email_sent

from datetime import datetime
