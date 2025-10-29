from flask import Flask, jsonify, request, render_template, send_from_directory
from flask_cors import CORS
import cv2
import threading
import time
from datetime import datetime

from database.db_setup import (
    init_db, add_detection, add_vehicle_info, 
    is_resident_vehicle, get_recent_detections,
    get_vehicle_info, search_detections, add_resident_vehicle
)
from detection.detector import PlateDetector
from detection.ocr_reader import OCRReader
from integration.excise_lookup import ExciseLookup
from utils.config import Config
from utils.logger import log_info, log_error, log_warning

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = Config.SECRET_KEY

detector = None
ocr_reader = None
excise_lookup = None
detection_thread = None
is_running = False

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/detections', methods=['GET'])
def get_detections():
    try:
        limit = request.args.get('limit', 50, type=int)
        detections = get_recent_detections(limit)
        return jsonify({'success': True, 'detections': detections})
    except Exception as e:
        log_error(f"Error fetching detections: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search():
    try:
        plate_number = request.args.get('plate_number')
        status = request.args.get('status')
        
        detections = search_detections(plate_number=plate_number, status=status)
        return jsonify({'success': True, 'detections': detections})
    except Exception as e:
        log_error(f"Error searching detections: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/vehicle/<plate_number>', methods=['GET'])
def get_vehicle(plate_number):
    try:
        vehicle_info = get_vehicle_info(plate_number)
        if vehicle_info:
            return jsonify({'success': True, 'vehicle': vehicle_info})
        else:
            return jsonify({'success': False, 'error': 'Vehicle not found'}), 404
    except Exception as e:
        log_error(f"Error fetching vehicle info: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/resident/add', methods=['POST'])
def add_resident():
    try:
        data = request.json
        plate_number = data.get('plate_number')
        resident_name = data.get('resident_name')
        apartment_no = data.get('apartment_no')
        
        if not all([plate_number, resident_name, apartment_no]):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        resident_id = add_resident_vehicle(plate_number, resident_name, apartment_no)
        if resident_id:
            return jsonify({'success': True, 'id': resident_id})
        else:
            return jsonify({'success': False, 'error': 'Failed to add resident'}), 500
    except Exception as e:
        log_error(f"Error adding resident: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        'success': True,
        'system_running': is_running,
        'detector_loaded': detector is not None,
        'ocr_loaded': ocr_reader is not None
    })

@app.route('/static/captured_frames/<path:filename>')
def serve_frame(filename):
    return send_from_directory(Config.CAPTURED_FRAMES_DIR, filename)

@app.route('/static/detected_plates/<path:filename>')
def serve_plate(filename):
    return send_from_directory(Config.DETECTED_PLATES_DIR, filename)

def process_detected_plate(plate_image_path, plate_number):
    try:
        is_resident = is_resident_vehicle(plate_number)
        
        if is_resident:
            status = "Resident"
            log_info(f"Resident vehicle detected: {plate_number}")
        else:
            status = "Visitor"
            log_info(f"Visitor vehicle detected: {plate_number}")
            
            existing_info = get_vehicle_info(plate_number)
            if not existing_info:
                vehicle_data = excise_lookup.get_vehicle_info(plate_number)
                if vehicle_data:
                    add_vehicle_info(
                        plate_number=vehicle_data['plate_number'],
                        owner_name=vehicle_data.get('owner_name'),
                        model=vehicle_data.get('model'),
                        registration_date=vehicle_data.get('registration_date'),
                        chassis_number=vehicle_data.get('chassis_number')
                    )
        
        detection_id = add_detection(plate_number, status, plate_image_path)
        return detection_id
        
    except Exception as e:
        log_error(f"Error processing detected plate: {str(e)}")
        return None

def detection_loop():
    global is_running
    
    cap = detector.detect_from_camera()
    if cap is None:
        log_error("Failed to initialize camera")
        is_running = False
        return
    
    log_info("Detection loop started")
    last_detection_time = {}
    
    while is_running:
        try:
            ret, frame = cap.read()
            
            if not ret:
                log_warning("Failed to read frame from camera")
                time.sleep(1)
                continue
            
            cropped_plate, coordinates, plate_path = detector.process_frame(frame)
            
            if cropped_plate is not None and plate_path:
                plate_number = ocr_reader.read_plate_from_image(cropped_plate)
                
                if plate_number:
                    current_time = time.time()
                    
                    if plate_number not in last_detection_time or \
                       (current_time - last_detection_time[plate_number]) > 30:
                        
                        process_detected_plate(plate_path, plate_number)
                        last_detection_time[plate_number] = current_time
                    else:
                        log_info(f"Skipping recent detection of {plate_number}")
            
            time.sleep(0.5)
            
        except Exception as e:
            log_error(f"Error in detection loop: {str(e)}")
            time.sleep(1)
    
    cap.release()
    log_info("Detection loop stopped")

@app.route('/api/start_detection', methods=['POST'])
def start_detection():
    global detection_thread, is_running
    
    if is_running:
        return jsonify({'success': False, 'error': 'Detection already running'})
    
    is_running = True
    detection_thread = threading.Thread(target=detection_loop, daemon=True)
    detection_thread.start()
    
    log_info("Detection started")
    return jsonify({'success': True, 'message': 'Detection started'})

@app.route('/api/stop_detection', methods=['POST'])
def stop_detection():
    global is_running
    
    if not is_running:
        return jsonify({'success': False, 'error': 'Detection not running'})
    
    is_running = False
    log_info("Detection stopped")
    return jsonify({'success': True, 'message': 'Detection stopped'})

def initialize_system():
    global detector, ocr_reader, excise_lookup
    
    try:
        log_info("Initializing vehicle identification system...")
        
        init_db()
        log_info("Database initialized")
        
        detector = PlateDetector()
        log_info("Detector initialized")
        
        ocr_reader = OCRReader()
        log_info("OCR reader initialized")
        
        excise_lookup = ExciseLookup()
        log_info("Excise lookup initialized")
        
        log_info("System initialized successfully")
        
    except Exception as e:
        log_error(f"Failed to initialize system: {str(e)}")
        import traceback
        log_error(traceback.format_exc())
        raise

if __name__ == '__main__':
    initialize_system()
    
    log_info(f"Starting Flask server on {Config.FLASK_HOST}:{Config.FLASK_PORT}")
    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG
    )
