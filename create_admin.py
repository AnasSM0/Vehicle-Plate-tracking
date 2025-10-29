from database.db_setup import init_db
from database.auth_helpers import create_user
from utils.logger import log_info

def create_admin_user():
    log_info("Creating initial admin user...")
    
    init_db()
    
    admin_id = create_user(
        username='admin',
        email='admin@vehiclesystem.com',
        password='admin123',
        role='admin',
        phone='+1234567890'
    )
    
    if admin_id:
        log_info("✅ Admin user created successfully!")
        print("\n" + "="*50)
        print("Admin User Created Successfully!")
        print("="*50)
        print("\nLogin Credentials:")
        print("  Username: admin")
        print("  Password: admin123")
        print("  Role: admin")
        print("\n⚠️  IMPORTANT: Change the password after first login!")
        print("="*50 + "\n")
    else:
        log_info("Admin user already exists or creation failed")
        print("\nAdmin user may already exist. Try logging in with:")
        print("  Username: admin")
        print("  Password: admin123\n")

if __name__ == "__main__":
    create_admin_user()
