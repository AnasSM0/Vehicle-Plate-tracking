from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from database.models import Base, DetectedVehicle, VehicleInfo, ResidentVehicle, AccessLog
from utils.config import Config
from utils.logger import log_info, log_error
from datetime import datetime

engine = create_engine(Config.DATABASE_URL, echo=False)
SessionLocal = scoped_session(sessionmaker(bind=engine))

def init_db():
    try:
        Base.metadata.create_all(engine)
        log_info("Database tables created successfully")
    except Exception as e:
        log_error(f"Error creating database tables: {str(e)}")
        raise

def get_session():
    return SessionLocal()

def close_session(session):
    session.close()

def add_detection(plate_number, status, image_path=None):
    session = get_session()
    try:
        detection = DetectedVehicle(
            plate_number=plate_number,
            status=status,
            image_path=image_path,
            timestamp=datetime.utcnow()
        )
        session.add(detection)
        session.commit()
        detection_id = detection.id
        log_info(f"Added detection: {plate_number} with status {status}")
        return detection_id
    except Exception as e:
        session.rollback()
        log_error(f"Error adding detection: {str(e)}")
        return None
    finally:
        close_session(session)

def add_vehicle_info(plate_number, owner_name=None, model=None, registration_date=None, chassis_number=None):
    session = get_session()
    try:
        existing = session.query(VehicleInfo).filter_by(plate_number=plate_number).first()
        if existing:
            log_info(f"Vehicle info already exists for {plate_number}")
            return existing.id
        
        vehicle_info = VehicleInfo(
            plate_number=plate_number,
            owner_name=owner_name,
            model=model,
            registration_date=registration_date,
            chassis_number=chassis_number
        )
        session.add(vehicle_info)
        session.commit()
        vehicle_info_id = vehicle_info.id
        log_info(f"Added vehicle info for {plate_number}")
        return vehicle_info_id
    except Exception as e:
        session.rollback()
        log_error(f"Error adding vehicle info: {str(e)}")
        return None
    finally:
        close_session(session)

def is_resident_vehicle(plate_number):
    session = get_session()
    try:
        resident = session.query(ResidentVehicle).filter_by(plate_number=plate_number).first()
        return resident is not None
    except Exception as e:
        log_error(f"Error checking resident status: {str(e)}")
        return False
    finally:
        close_session(session)

def get_recent_detections(limit=50):
    session = get_session()
    try:
        detections = session.query(DetectedVehicle).order_by(
            DetectedVehicle.timestamp.desc()
        ).limit(limit).all()
        return [d.to_dict() for d in detections]
    except Exception as e:
        log_error(f"Error fetching recent detections: {str(e)}")
        return []
    finally:
        close_session(session)

def get_vehicle_info(plate_number):
    session = get_session()
    try:
        vehicle = session.query(VehicleInfo).filter_by(plate_number=plate_number).first()
        return vehicle.to_dict() if vehicle else None
    except Exception as e:
        log_error(f"Error fetching vehicle info: {str(e)}")
        return None
    finally:
        close_session(session)

def add_resident_vehicle(plate_number, resident_name, apartment_no):
    session = get_session()
    try:
        existing = session.query(ResidentVehicle).filter_by(plate_number=plate_number).first()
        if existing:
            log_info(f"Resident vehicle already exists: {plate_number}")
            return existing.id
        
        resident = ResidentVehicle(
            plate_number=plate_number,
            resident_name=resident_name,
            apartment_no=apartment_no
        )
        session.add(resident)
        session.commit()
        resident_id = resident.id
        log_info(f"Added resident vehicle: {plate_number}")
        return resident_id
    except Exception as e:
        session.rollback()
        log_error(f"Error adding resident vehicle: {str(e)}")
        return None
    finally:
        close_session(session)

def search_detections(plate_number=None, status=None, start_date=None, end_date=None):
    session = get_session()
    try:
        query = session.query(DetectedVehicle)
        
        if plate_number:
            query = query.filter(DetectedVehicle.plate_number.like(f'%{plate_number}%'))
        
        if status:
            query = query.filter(DetectedVehicle.status == status)
        
        if start_date:
            query = query.filter(DetectedVehicle.timestamp >= start_date)
        
        if end_date:
            query = query.filter(DetectedVehicle.timestamp <= end_date)
        
        detections = query.order_by(DetectedVehicle.timestamp.desc()).all()
        return [d.to_dict() for d in detections]
    except Exception as e:
        log_error(f"Error searching detections: {str(e)}")
        return []
    finally:
        close_session(session)

def add_access_log(vehicle_id, status, entry_time=None, exit_time=None):
    session = get_session()
    try:
        access_log = AccessLog(
            vehicle_id=vehicle_id,
            entry_time=entry_time or datetime.utcnow(),
            exit_time=exit_time,
            status=status
        )
        session.add(access_log)
        session.commit()
        log_id = access_log.id
        log_info(f"Added access log for vehicle_id {vehicle_id}")
        return log_id
    except Exception as e:
        session.rollback()
        log_error(f"Error adding access log: {str(e)}")
        return None
    finally:
        close_session(session)
