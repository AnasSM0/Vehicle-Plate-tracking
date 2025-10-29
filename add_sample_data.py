from database.db_setup import add_resident_vehicle, add_detection, add_vehicle_info
from utils.logger import log_info

def add_sample_data():
    log_info("Adding sample resident vehicles...")
    
    add_resident_vehicle("ABC1234", "John Doe", "A-101")
    add_resident_vehicle("XYZ5678", "Jane Smith", "B-205")
    add_resident_vehicle("LMN9012", "Bob Johnson", "C-302")
    
    log_info("Adding sample vehicle info...")
    
    add_vehicle_info(
        plate_number="DEF3456",
        owner_name="Alice Brown",
        model="Toyota Camry 2020",
        registration_date="2020-05-15",
        chassis_number="CH1234567890"
    )
    
    add_vehicle_info(
        plate_number="GHI7890",
        owner_name="Charlie Wilson",
        model="Honda Civic 2021",
        registration_date="2021-08-22",
        chassis_number="CH0987654321"
    )
    
    log_info("Adding sample detections...")
    
    add_detection("ABC1234", "Resident")
    add_detection("DEF3456", "Visitor")
    add_detection("XYZ5678", "Resident")
    add_detection("GHI7890", "Visitor")
    add_detection("LMN9012", "Resident")
    
    log_info("Sample data added successfully!")
    print("\nSample data has been added to the database!")
    print("\nResident Vehicles:")
    print("  - ABC1234 (John Doe, A-101)")
    print("  - XYZ5678 (Jane Smith, B-205)")
    print("  - LMN9012 (Bob Johnson, C-302)")
    print("\nVisitor Vehicles:")
    print("  - DEF3456 (Alice Brown, Toyota Camry)")
    print("  - GHI7890 (Charlie Wilson, Honda Civic)")
    print("\nRefresh the dashboard to see the detections!")

if __name__ == "__main__":
    add_sample_data()
