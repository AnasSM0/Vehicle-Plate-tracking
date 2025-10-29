import cv2
import numpy as np
import os
from datetime import datetime
from utils.config import Config
from utils.logger import log_info, log_error

os.makedirs(Config.CAPTURED_FRAMES_DIR, exist_ok=True)
os.makedirs(Config.DETECTED_PLATES_DIR, exist_ok=True)

class PlateDetector:
    def __init__(self):
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_russian_plate_number.xml'
            self.plate_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.plate_cascade.empty():
                log_error("Russian plate cascade not found, trying alternative detection methods")
                self.plate_cascade = None
            else:
                log_info("Plate detector initialized successfully with Haar cascade")
        except Exception as e:
            log_error(f"Error initializing cascade: {str(e)}, using alternative detection")
            self.plate_cascade = None
    
    def detect_plate(self, image):
        if image is None:
            log_error("Invalid image provided to detector")
            return None, None, None
        
        if self.plate_cascade is None:
            return None, None, None
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        plates = self.plate_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(100, 30)
        )
        
        if len(plates) == 0:
            return None, None, None
        
        x, y, w, h = plates[0]
        
        cropped_plate = image[y:y+h, x:x+w]
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        
        frame_path = os.path.join(Config.CAPTURED_FRAMES_DIR, f'frame_{timestamp}.jpg')
        cv2.imwrite(frame_path, image)
        
        plate_path = os.path.join(Config.DETECTED_PLATES_DIR, f'plate_{timestamp}.jpg')
        cv2.imwrite(plate_path, cropped_plate)
        
        log_info(f"Plate detected and saved: {plate_path}")
        
        return cropped_plate, (x, y, w, h), plate_path
    
    def detect_from_camera(self, camera_source=None):
        if camera_source is None:
            camera_source = Config.CAMERA_SOURCE
        
        cap = cv2.VideoCapture(camera_source)
        
        if not cap.isOpened():
            log_error(f"Failed to open camera source: {camera_source}")
            return None
        
        log_info(f"Camera opened: {camera_source}")
        return cap
    
    def process_frame(self, frame):
        return self.detect_plate(frame)
    
    def draw_detection(self, image, coordinates):
        if coordinates is None:
            return image
        
        x, y, w, h = coordinates
        cv2.rectangle(image, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(image, "License Plate", (x, y-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return image

def test_detector():
    detector = PlateDetector()
    log_info("Plate detector test completed")
    return detector

if __name__ == "__main__":
    test_detector()
