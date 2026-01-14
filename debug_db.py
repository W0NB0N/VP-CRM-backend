from app.database import SessionLocal
from app.models.admin import Admin
from app.utils.security import get_password_hash

def check_db():
    db = SessionLocal()
    try:
        print("Checking Admin table...")
        admins = db.query(Admin).all()
        print(f"Total admins found: {len(admins)}")
        for admin in admins:
            print(f"ID: {admin.id}, Username: {admin.username}, Hash: {admin.password_hash[:10]}...")
        
        if len(admins) == 0:
            print("No admins found. Attempting to create default admin...")
            hashed_pw = get_password_hash("admin123")
            new_admin = Admin(username="admin", password_hash=hashed_pw)
            db.add(new_admin)
            db.commit()
            print("Created default admin: admin / admin123")
        else:
             # Force reset password for 'admin' user if it exists
            admin = db.query(Admin).filter(Admin.username == "admin").first()
            if admin:
                print("Resetting password for 'admin' to 'admin123'...")
                admin.password_hash = get_password_hash("admin123")
                db.commit()
                print("Password reset successfully.")
            else:
                print("Admin user 'admin' not found among existing users.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_db()
