import logging
import os
from datetime import datetime

os.makedirs('logs', exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/vehicle_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('VehicleSystem')

def log_detection(plate_number, status, image_path=None):
    logger.info(f"DETECTION: Plate={plate_number}, Status={status}, Image={image_path}")

def log_ocr_error(error_msg, image_path=None):
    logger.error(f"OCR_ERROR: {error_msg}, Image={image_path}")

def log_network_failure(error_msg, plate_number=None):
    logger.error(f"NETWORK_ERROR: {error_msg}, Plate={plate_number}")

def log_info(message):
    logger.info(message)

def log_error(message):
    logger.error(message)

def log_warning(message):
    logger.warning(message)
