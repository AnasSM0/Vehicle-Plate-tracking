import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://localhost/vehicle_db')
    
    CAMERA_SOURCE = int(os.getenv('CAMERA_SOURCE', 0))
    
    TESSERACT_CMD = os.getenv('TESSERACT_CMD', '/nix/store/*/bin/tesseract')
    
    CAPTURED_FRAMES_DIR = 'static/captured_frames'
    DETECTED_PLATES_DIR = 'static/detected_plates'
    
    EXCISE_WEBSITE_URL = os.getenv('EXCISE_WEBSITE_URL', 'https://example-excise.gov/vehicleinfo')
    
    PLATE_DETECTION_CONFIDENCE = float(os.getenv('PLATE_DETECTION_CONFIDENCE', 0.3))
    
    MAX_DETECTIONS_DISPLAY = int(os.getenv('MAX_DETECTIONS_DISPLAY', 50))
    
    LOG_FILE = 'logs/vehicle_system.log'
    
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    FLASK_HOST = '0.0.0.0'
    FLASK_PORT = 5000
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
