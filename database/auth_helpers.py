from database.models import User, AlertLog
from database.db_setup import get_session, close_session
from utils.logger import log_info, log_error
from datetime import datetime

def create_user(username, email, password, role='security_guard', phone=None):
    session = get_session()
    try:
        existing = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing:
            log_error(f"User already exists: {username} or {email}")
            return None
        
        user = User(
            username=username,
            email=email,
            role=role,
            phone=phone
        )
        user.set_password(password)
        
        session.add(user)
        session.commit()
        user_id = user.id
        log_info(f"Created user: {username} with role {role}")
        return user_id
    except Exception as e:
        session.rollback()
        log_error(f"Error creating user: {str(e)}")
        return None
    finally:
        close_session(session)

def get_user_by_username(username):
    session = get_session()
    try:
        user = session.query(User).filter_by(username=username).first()
        return user
    except Exception as e:
        log_error(f"Error fetching user: {str(e)}")
        return None
    finally:
        close_session(session)

def get_user_by_id(user_id):
    session = get_session()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        return user
    except Exception as e:
        log_error(f"Error fetching user by ID: {str(e)}")
        return None
    finally:
        close_session(session)

def get_users_with_notifications(notification_type='sms'):
    session = get_session()
    try:
        if notification_type == 'sms':
            users = session.query(User).filter(
                User.sms_notifications == True,
                User.phone.isnot(None),
                User.is_active == True
            ).all()
        else:
            users = session.query(User).filter(
                User.email_notifications == True,
                User.is_active == True
            ).all()
        return users
    except Exception as e:
        log_error(f"Error fetching notification users: {str(e)}")
        return []
    finally:
        close_session(session)

def update_user_notifications(user_id, sms_enabled=None, email_enabled=None, phone=None):
    session = get_session()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        if not user:
            return False
        
        if sms_enabled is not None:
            user.sms_notifications = sms_enabled
        if email_enabled is not None:
            user.email_notifications = email_enabled
        if phone is not None:
            user.phone = phone
        
        session.commit()
        log_info(f"Updated notifications for user {user.username}")
        return True
    except Exception as e:
        session.rollback()
        log_error(f"Error updating user notifications: {str(e)}")
        return False
    finally:
        close_session(session)

def log_alert(detection_id, alert_type, recipient, message, status='sent'):
    session = get_session()
    try:
        alert = AlertLog(
            detection_id=detection_id,
            alert_type=alert_type,
            recipient=recipient,
            message=message,
            status=status,
            sent_at=datetime.utcnow()
        )
        session.add(alert)
        session.commit()
        log_info(f"Logged {alert_type} alert to {recipient}")
        return alert.id
    except Exception as e:
        session.rollback()
        log_error(f"Error logging alert: {str(e)}")
        return None
    finally:
        close_session(session)

def get_admin_users():
    session = get_session()
    try:
        admins = session.query(User).filter_by(role='admin', is_active=True).all()
        return admins
    except Exception as e:
        log_error(f"Error fetching admin users: {str(e)}")
        return []
    finally:
        close_session(session)
