# Vehicle Identification and Management System

## Overview
A complete Flask-based AI system that automatically detects vehicle number plates from a camera feed, retrieves corresponding vehicle and owner details, classifies whether the vehicle belongs to a resident or a visitor, and stores all data in a PostgreSQL database.

## Current State
- Full implementation of license plate detection and OCR system
- PostgreSQL database integration with SQLAlchemy ORM
- Web-based admin dashboard for viewing detections
- Real-time vehicle classification (Resident/Visitor)
- Web scraping integration for excise website lookup

## Recent Changes (October 29, 2025)
- Created project structure with modular architecture
- Implemented database models: DetectedVehicle, VehicleInfo, ResidentVehicle, AccessLog
- Built OpenCV-based license plate detector using Haar cascades
- Integrated Tesseract OCR for text extraction from plates
- Created Flask REST API with endpoints for detections, search, and resident management
- Developed web dashboard with real-time updates and search functionality
- Implemented excise website lookup with mock data fallback
- Added comprehensive logging system

## Project Architecture

### Backend Structure
- `main.py` - Flask application entry point with API endpoints
- `database/` - Database models and connection setup
  - `models.py` - SQLAlchemy ORM models
  - `db_setup.py` - Database initialization and helper functions
- `detection/` - Computer vision modules
  - `detector.py` - OpenCV-based plate detection
  - `ocr_reader.py` - Tesseract OCR for text extraction
- `integration/` - External service integrations
  - `excise_lookup.py` - Vehicle info lookup from excise website
- `utils/` - Utility modules
  - `config.py` - Configuration and environment variables
  - `logger.py` - Logging utilities
- `templates/` - HTML templates for web dashboard
- `static/` - Static files and captured images

### Database Schema
- **detected_vehicles**: Stores all vehicle detections with timestamps
- **vehicle_info**: Stores vehicle and owner details from excise lookup
- **resident_vehicles**: Maintains list of registered resident vehicles
- **access_logs**: Tracks entry/exit times for vehicles

## Tech Stack
- **Backend**: Flask, SQLAlchemy, PostgreSQL
- **Computer Vision**: OpenCV, Haar Cascades
- **OCR**: Tesseract
- **Web Scraping**: Requests, BeautifulSoup4
- **Frontend**: HTML, CSS, JavaScript

## API Endpoints
- `GET /` - Dashboard interface
- `GET /api/detections` - Get recent detections
- `GET /api/search` - Search detections by plate/status
- `GET /api/vehicle/<plate>` - Get vehicle info
- `POST /api/resident/add` - Add resident vehicle
- `POST /api/start_detection` - Start camera detection
- `POST /api/stop_detection` - Stop camera detection
- `GET /api/status` - Get system status

## Features
- Real-time license plate detection from camera feed
- OCR text extraction with preprocessing
- Automatic resident/visitor classification
- Vehicle info lookup from excise website
- PostgreSQL data persistence
- Web dashboard with search and filters
- Image storage of captured frames and plates
- Comprehensive error logging

## User Preferences
- Standard Python coding style
- Modular architecture with clear separation of concerns
- Comprehensive error handling and logging
- RESTful API design patterns
