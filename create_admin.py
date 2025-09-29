#!/usr/bin/env python3
"""
Script to create the first admin user for the logistics platform.
Run this script from the backend directory.
"""
import os
import sys
from getpass import getpass

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), "app"))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.user import User, UserRole
from app.schemas.user import UserCreate
from app.crud.user import create_user, get_user_by_email

def create_admin_user():
    """Create the first admin user interactively"""
    
    print("🔐 Creating First Admin User for Logistics Platform")
    print("=" * 50)
    
    # Get user input
    email = input("Admin Email: ").strip()
    if not email:
        print("❌ Email is required!")
        return False
        
    first_name = input("First Name: ").strip()
    if not first_name:
        print("❌ First name is required!")
        return False
        
    last_name = input("Last Name: ").strip()
    if not last_name:
        print("❌ Last name is required!")
        return False
        
    phone_number = input("Phone Number (optional): ").strip() or None
    
    password = getpass("Password: ")
    if not password:
        print("❌ Password is required!")
        return False
        
    confirm_password = getpass("Confirm Password: ")
    if password != confirm_password:
        print("❌ Passwords do not match!")
        return False
    
    # Create database session
    db: Session = SessionLocal()
    
    try:
        # Check if user already exists
        existing_user = get_user_by_email(db, email=email)
        if existing_user:
            print(f"❌ User with email {email} already exists!")
            return False
        
        # Create user data
        user_data = UserCreate(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            password=password
        )
        
        # Create the user
        new_user = create_user(db, user_in=user_data)
        
        # Update user role to admin
        new_user.role = UserRole.ADMIN
        db.commit()
        db.refresh(new_user)
        
        print(f"✅ Admin user created successfully!")
        print(f"📧 Email: {new_user.email}")
        print(f"👤 Name: {new_user.first_name} {new_user.last_name}")
        print(f"🔑 Role: {new_user.role.value}")
        print(f"📱 Phone: {new_user.phone_number or 'Not provided'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating admin user: {str(e)}")
        db.rollback()
        return False
        
    finally:
        db.close()

def create_default_admin():
    """Create a default admin user with predefined credentials"""
    print("🔐 Creating Default Admin User")
    print("=" * 30)
    
    # Default admin credentials
    default_admin = UserCreate(
        email="admin@logistics.com",
        first_name="System",
        last_name="Administrator",
        phone_number=None,
        password="admin123"  # Change this in production!
    )
    
    # Create database session
    db: Session = SessionLocal()
    
    try:
        # Check if admin already exists
        existing_user = get_user_by_email(db, email=default_admin.email)
        if existing_user:
            print(f"ℹ️  Default admin user already exists: {default_admin.email}")
            return True
        
        # Create the user
        new_user = create_user(db, user_in=default_admin)
        
        # Update user role to admin
        new_user.role = UserRole.ADMIN
        db.commit()
        db.refresh(new_user)
        
        print(f"✅ Default admin user created!")
        print(f"📧 Email: {new_user.email}")
        print(f"🔑 Password: admin123")
        print(f"⚠️  IMPORTANT: Change the password after first login!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating default admin: {str(e)}")
        db.rollback()
        return False
        
    finally:
        db.close()

if __name__ == "__main__":
    print("Logistics Platform - Admin User Creation")
    print("=" * 40)
    
    choice = input("""
Choose an option:
1. Create admin user interactively
2. Create default admin user (admin@logistics.com / admin123)
3. Exit

Enter choice (1-3): """).strip()
    
    if choice == "1":
        create_admin_user()
    elif choice == "2":
        create_default_admin()
    elif choice == "3":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice!")