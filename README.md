# Vehicle Identification and Management System

A complete Flask-based AI system that automatically detects vehicle license plates from a camera feed, retrieves corresponding vehicle and owner details, classifies whether the vehicle belongs to a resident or a visitor, and stores all data in a PostgreSQL database.

## Features

- **Real-time License Plate Detection**: Uses OpenCV Haar cascades to detect license plates from camera feed
- **OCR Text Extraction**: Tesseract OCR extracts text from detected plates with preprocessing
- **Automatic Classification**: Instantly identifies vehicles as Resident, Visitor, or Unknown
- **Vehicle Info Lookup**: Web scraping integration to fetch vehicle details from excise website
- **PostgreSQL Database**: Persistent storage of all detections, vehicle info, and access logs
- **Web Dashboard**: Beautiful, responsive admin interface for viewing and searching detections
- **RESTful API**: Complete API for integration with other systems
- **Comprehensive Logging**: Detailed logs for detections, errors, and network issues

## Tech Stack

- **Backend**: Flask, SQLAlchemy, Flask-CORS
- **Database**: PostgreSQL
- **Computer Vision**: OpenCV (Haar Cascades)
- **OCR**: Tesseract OCR
- **Web Scraping**: Requests, BeautifulSoup4
- **Frontend**: HTML, CSS, JavaScript

## Project Structure

```
vehicle_identification_system/
├── main.py                     # Flask application entry point
├── database/
│   ├── models.py               # SQLAlchemy ORM models
│   └── db_setup.py             # Database connection and helpers
├── detection/
│   ├── detector.py             # OpenCV plate detection
│   └── ocr_reader.py           # Tesseract OCR reader
├── integration/
│   └── excise_lookup.py        # Vehicle info lookup service
├── utils/
│   ├── config.py               # Configuration and environment variables
│   └── logger.py               # Logging utilities
├── templates/
│   └── dashboard.html          # Web dashboard interface
└── static/
    ├── captured_frames/        # Stored camera frames
    └── detected_plates/        # Cropped plate images
```

## Database Schema

### Tables

1. **detected_vehicles**: All vehicle detections with timestamps
   - id, plate_number, image_path, timestamp, status

2. **vehicle_info**: Vehicle and owner details from excise lookup
   - id, plate_number, owner_name, model, registration_date, chassis_number

3. **resident_vehicles**: Registered resident vehicles
   - id, plate_number, resident_name, apartment_no

4. **access_logs**: Entry/exit tracking for vehicles
   - id, vehicle_id, entry_time, exit_time, status

## API Endpoints

### Dashboard
- `GET /` - Main dashboard interface

### Detections
- `GET /api/detections?limit=50` - Get recent detections
- `GET /api/search?plate_number=ABC&status=Resident` - Search detections

### Vehicle Management
- `GET /api/vehicle/<plate_number>` - Get vehicle info
- `POST /api/resident/add` - Add resident vehicle
  ```json
  {
    "plate_number": "ABC1234",
    "resident_name": "John Doe",
    "apartment_no": "A-101"
  }
  ```

### System Control
- `GET /api/status` - Get system status
- `POST /api/start_detection` - Start camera detection
- `POST /api/stop_detection` - Stop camera detection

## Getting Started

### Prerequisites

All dependencies are pre-installed:
- Python 3.11
- Flask
- SQLAlchemy
- OpenCV
- Tesseract OCR
- PostgreSQL

### Running the Application

The application starts automatically. Access the dashboard at:
```
http://localhost:5000
```

### Adding Sample Data

To populate the database with sample resident vehicles and detections:

```bash
python add_sample_data.py
```

This will add:
- 3 resident vehicles
- 2 visitor vehicles
- 5 sample detections

### Using the Dashboard

1. **View Detections**: The main table shows all recent vehicle detections
2. **Search**: Use the search box to filter by plate number or status
3. **Add Residents**: Click "Add Resident" to register a new resident vehicle
4. **Start Detection**: Click "Start Detection" to begin camera monitoring
5. **Refresh**: Click "Refresh" to update the detection list

## How It Works

### Detection Workflow

1. **Camera Capture**: System captures frames from the camera feed
2. **Plate Detection**: OpenCV Haar cascade detects license plate regions
3. **Image Processing**: Detected plate is cropped and saved
4. **OCR Extraction**: Tesseract extracts text from the plate image
5. **Database Lookup**: System checks if plate belongs to a resident
6. **Classification**: Vehicle is marked as Resident, Visitor, or Unknown
7. **Info Retrieval**: For visitors, system fetches details from excise website
8. **Storage**: All data is saved to PostgreSQL database
9. **Display**: Detection appears in real-time on the dashboard

### Key Components

**PlateDetector** (`detection/detector.py`)
- Initializes OpenCV Haar cascade classifier
- Detects license plate regions in images
- Saves captured frames and cropped plates

**OCRReader** (`detection/ocr_reader.py`)
- Preprocesses images for better OCR accuracy
- Extracts and cleans text from plate images
- Returns validated plate numbers

**ExciseLookup** (`integration/excise_lookup.py`)
- Fetches vehicle info from excise website
- Parses HTML response for owner and vehicle details
- Provides fallback mock data when needed

**Database** (`database/db_setup.py`)
- Manages PostgreSQL connections
- Provides helper functions for CRUD operations
- Handles resident vehicle checking

## Configuration

Environment variables can be set in `.env` file:

```env
DATABASE_URL=postgresql://user:pass@host/dbname
CAMERA_SOURCE=0
EXCISE_WEBSITE_URL=https://example-excise.gov/vehicleinfo
FLASK_DEBUG=False
```

## System Requirements

- Camera device (webcam, USB camera, or RTSP stream)
- PostgreSQL database
- Sufficient storage for captured images
- Network connectivity for excise website lookup

## Functional Requirements

- Detect number plates with ≥90% accuracy under clear visibility
- OCR reading accuracy ≥85%
- Data retrieval and logging within 5 seconds per vehicle
- Store all data persistently in PostgreSQL
- Display at least last 50 detections on dashboard

## Logging

Logs are stored in `logs/vehicle_system.log` and include:
- Successful detections with plate numbers
- OCR errors and failures
- Network failures during excise lookup
- System initialization and errors

## Troubleshooting

**Camera not detected:**
- Check CAMERA_SOURCE environment variable
- Ensure camera permissions are granted
- Try different camera indices (0, 1, 2...)

**OCR not working:**
- Tesseract is pre-configured at: `/nix/store/.../bin/tesseract`
- Check image quality and lighting conditions
- Adjust preprocessing parameters in ocr_reader.py

**Database connection errors:**
- Verify DATABASE_URL environment variable
- Check PostgreSQL service is running
- Ensure database credentials are correct

## Future Enhancements

- SMS/Email notifications for unrecognized vehicles
- Smart gate barrier integration for automatic access
- Face recognition for dual-layer authentication
- Weekly/monthly vehicle activity reports
- Mobile application for guards
- Advanced analytics and dashboards
- Integration with parking management systems

## License

This project is provided as-is for educational and commercial use.

## Support

For issues and questions, check the logs in `logs/vehicle_system.log` for detailed error messages.
