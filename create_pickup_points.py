#!/usr/bin/env python3
"""
Script to create 20 fake pickup points using Faker library.
Run this script from the backend directory.
"""
import os
import sys
from datetime import time
import random

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), "app"))

from faker import Faker
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.pickup_point import PickupPoint

# Initialize Faker
fake = Faker()

def create_fake_pickup_points(count=20):
    """Create fake pickup points"""
    
    print(f"🏪 Creating {count} Fake Pickup Points")
    print("=" * 40)
    
    # Create database session
    db: Session = SessionLocal()
    
    try:
        created_count = 0
        
        for i in range(count):
            # Generate random coordinates (focusing on major US cities for realism)
            latitude = fake.latitude()
            longitude = fake.longitude()
            
            # Generate realistic business hours
            opening_hour = random.randint(6, 10)  # Open between 6 AM - 10 AM
            closing_hour = random.randint(17, 22)  # Close between 5 PM - 10 PM
            
            pickup_point = PickupPoint(
                name=f"{fake.company()} {random.choice(['Pickup Point', 'Distribution Center', 'Hub', 'Station'])}",
                address=fake.street_address() + ", " + fake.city() + ", " + fake.state_abbr() + " " + fake.postcode(),
                latitude=float(latitude),
                longitude=float(longitude),
                capacity=random.randint(50, 500),  # Random capacity between 50-500
                current_packages=random.randint(0, 50),  # Current packages in use
                is_active=random.choice([True, True, True, False]),  # 75% active
                opening_time=time(opening_hour, random.choice([0, 30])),
                closing_time=time(closing_hour, random.choice([0, 30])),
                description=fake.text(max_nb_chars=200),  # Random description
                contact_phone=fake.phone_number()
            )
            
            db.add(pickup_point)
            created_count += 1
            
            print(f"✓ Created: {pickup_point.name}")
            print(f"  📍 {pickup_point.address}")
            print(f"  🌍 Lat/Lng: {pickup_point.latitude:.4f}, {pickup_point.longitude:.4f}")
            print(f"  📦 Capacity: {pickup_point.capacity} (Current: {pickup_point.current_packages})")
            print(f"  🕐 Hours: {pickup_point.opening_time} - {pickup_point.closing_time}")
            print(f"  📞 Phone: {pickup_point.contact_phone}")
            print(f"  {'🟢' if pickup_point.is_active else '🔴'} {'Active' if pickup_point.is_active else 'Inactive'}")
            print()
        
        # Commit all changes
        db.commit()
        
        print(f"\n✅ Successfully created {created_count} pickup points!")
        
        # Show summary
        active_count = db.query(PickupPoint).filter(PickupPoint.is_active == True).count()
        total_count = db.query(PickupPoint).count()
        
        print(f"📊 Database Summary:")
        print(f"   Total Pickup Points: {total_count}")
        print(f"   Active: {active_count}")
        print(f"   Inactive: {total_count - active_count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating pickup points: {str(e)}")
        db.rollback()
        return False
        
    finally:
        db.close()

def list_pickup_points():
    """List all pickup points in the database"""
    print("📋 Current Pickup Points in Database")
    print("=" * 40)
    
    db: Session = SessionLocal()
    
    try:
        pickup_points = db.query(PickupPoint).all()
        
        if not pickup_points:
            print("No pickup points found in database.")
            return
        
        for i, pp in enumerate(pickup_points, 1):
            status = "🟢 Active" if pp.is_active else "🔴 Inactive"
            print(f"{i:2d}. {pp.name}")
            print(f"    📍 {pp.address}")
            print(f"    🌍 Coordinates: {pp.latitude:.4f}, {pp.longitude:.4f}")
            print(f"    📞 {pp.contact_phone or 'No phone'}")
            print(f"    🕐 {pp.opening_time or 'N/A'} - {pp.closing_time or 'N/A'}")
            print(f"    📦 Capacity: {pp.capacity} (Current: {pp.current_packages})")
            print(f"    📝 Description: {pp.description[:50]}..." if pp.description else "    📝 No description")
            print(f"    {status}")
            print()
        
    except Exception as e:
        print(f"❌ Error listing pickup points: {str(e)}")
        
    finally:
        db.close()

def clear_pickup_points():
    """Clear all pickup points from database"""
    print("🗑️  Clearing All Pickup Points")
    print("=" * 30)
    
    confirm = input("Are you sure you want to delete ALL pickup points? (yes/no): ").lower().strip()
    
    if confirm != 'yes':
        print("❌ Operation cancelled.")
        return False
    
    db: Session = SessionLocal()
    
    try:
        count = db.query(PickupPoint).count()
        db.query(PickupPoint).delete()
        db.commit()
        
        print(f"✅ Deleted {count} pickup points.")
        return True
        
    except Exception as e:
        print(f"❌ Error clearing pickup points: {str(e)}")
        db.rollback()
        return False
        
    finally:
        db.close()

if __name__ == "__main__":
    print("Logistics Platform - Pickup Points Generator")
    print("=" * 45)
    
    choice = input("""
Choose an option:
1. Create 20 fake pickup points
2. Create custom number of pickup points
3. List all pickup points
4. Clear all pickup points
5. Exit

Enter choice (1-5): """).strip()
    
    if choice == "1":
        create_fake_pickup_points(20)
    elif choice == "2":
        try:
            count = int(input("How many pickup points to create? "))
            if count > 0:
                create_fake_pickup_points(count)
            else:
                print("❌ Please enter a positive number.")
        except ValueError:
            print("❌ Please enter a valid number.")
    elif choice == "3":
        list_pickup_points()
    elif choice == "4":
        clear_pickup_points()
    elif choice == "5":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice!")