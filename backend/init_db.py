#!/usr/bin/env python3
"""
Database initialization script with sample data.
Run this to create tables and populate with test data.
"""

import sys
from datetime import datetime, date, time, timedelta
from database import SessionLocal, engine, Base
from models import Bus, Route, Stop, RouteStop, Trip, User
from auth import get_password_hash

def create_tables():
    """Create all tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")

def create_sample_data():
    """Create sample data for testing."""
    db = SessionLocal()
    
    try:
        print("\nCreating sample data...")
        
        existing_buses = db.query(Bus).count()
        if existing_buses > 0:
            print(f"Database already has {existing_buses} buses. Skipping sample data creation.")
            return
        
        print("1. Creating buses...")
        buses = [
            Bus(bus_id="KA01-1001", registration_number="KA01AB1001", model="Ashok Leyland", capacity=50, status="active"),
            Bus(bus_id="KA01-1002", registration_number="KA01AB1002", model="Tata Starbus", capacity=45, status="active"),
            Bus(bus_id="KA01-1003", registration_number="KA01AB1003", model="Volvo B7RLE", capacity=40, status="active"),
            Bus(bus_id="KA01-1004", registration_number="KA01AB1004", model="Ashok Leyland", capacity=50, status="maintenance"),
        ]
        db.add_all(buses)
        db.commit()
        print(f"✓ Created {len(buses)} buses")
        
        print("2. Creating routes...")
        routes = [
            Route(
                route_id="RT-500K",
                route_number="500K",
                route_name="Kempegowda - Hebbal",
                origin="Kempegowda Bus Station",
                destination="Hebbal",
                distance_km=15.5,
                route_geometry="LINESTRING(77.5716 12.9776, 77.5946 13.0359)"
            ),
            Route(
                route_id="RT-201",
                route_number="201",
                route_name="Shivajinagar - Electronic City",
                origin="Shivajinagar",
                destination="Electronic City",
                distance_km=28.0,
                route_geometry="LINESTRING(77.6067 12.9810, 77.6648 12.8456)"
            ),
        ]
        db.add_all(routes)
        db.commit()
        print(f"✓ Created {len(routes)} routes")
        
        print("3. Creating stops...")
        stops = [
            Stop(stop_id="STP-001", stop_name="Kempegowda Bus Station", location="POINT(77.5716 12.9776)", address="Majestic, Bengaluru"),
            Stop(stop_id="STP-002", stop_name="City Market", location="POINT(77.5830 12.9696)", address="City Market, Bengaluru"),
            Stop(stop_id="STP-003", stop_name="Shivajinagar", location="POINT(77.6067 12.9810)", address="Shivajinagar, Bengaluru"),
            Stop(stop_id="STP-004", stop_name="MG Road", location="POINT(77.6040 12.9753)", address="MG Road, Bengaluru"),
            Stop(stop_id="STP-005", stop_name="Indiranagar", location="POINT(77.6406 12.9716)", address="Indiranagar, Bengaluru"),
            Stop(stop_id="STP-006", stop_name="Hebbal", location="POINT(77.5946 13.0359)", address="Hebbal, Bengaluru"),
        ]
        db.add_all(stops)
        db.commit()
        print(f"✓ Created {len(stops)} stops")
        
        print("4. Creating route-stop mappings...")
        route_stops = [
            RouteStop(route_id="RT-500K", stop_id="STP-001", stop_sequence=1, distance_from_start_km=0.0, avg_time_from_start_min=0),
            RouteStop(route_id="RT-500K", stop_id="STP-002", stop_sequence=2, distance_from_start_km=2.5, avg_time_from_start_min=8),
            RouteStop(route_id="RT-500K", stop_id="STP-003", stop_sequence=3, distance_from_start_km=5.0, avg_time_from_start_min=15),
            RouteStop(route_id="RT-500K", stop_id="STP-004", stop_sequence=4, distance_from_start_km=8.5, avg_time_from_start_min=25),
            RouteStop(route_id="RT-500K", stop_id="STP-006", stop_sequence=5, distance_from_start_km=15.5, avg_time_from_start_min=45),
        ]
        db.add_all(route_stops)
        db.commit()
        print(f"✓ Created {len(route_stops)} route-stop mappings")
        
        print("5. Creating sample trips...")
        today = date.today()
        trips = [
            Trip(
                trip_id=f"TRP-{today.strftime('%Y%m%d')}-001",
                route_id="RT-500K",
                bus_id="KA01-1001",
                trip_date=today,
                scheduled_start_time=time(6, 0),
                status="active"
            ),
            Trip(
                trip_id=f"TRP-{today.strftime('%Y%m%d')}-002",
                route_id="RT-500K",
                bus_id="KA01-1002",
                trip_date=today,
                scheduled_start_time=time(6, 30),
                status="active"
            ),
        ]
        db.add_all(trips)
        db.commit()
        print(f"✓ Created {len(trips)} trips")
        
        print("6. Creating admin user...")
        admin_user = User(
            user_id="USR-ADMIN-001",
            email="admin@bustracking.gov.in",
            phone_number="+919876543210",
            hashed_password=get_password_hash("admin123"),
            is_active=True,
            is_admin=True
        )
        db.add(admin_user)
        db.commit()
        print("✓ Created admin user (email: admin@bustracking.gov.in, password: admin123)")
        
        print("\n✅ Sample data created successfully!")
        print("\nSummary:")
        print(f"  - Buses: {len(buses)}")
        print(f"  - Routes: {len(routes)}")
        print(f"  - Stops: {len(stops)}")
        print(f"  - Route-Stop mappings: {len(route_stops)}")
        print(f"  - Active trips: {len(trips)}")
        print(f"  - Admin user: 1")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

def main():
    print("=" * 60)
    print("Database Initialization")
    print("=" * 60)
    
    create_tables()
    
    response = input("\nDo you want to create sample data? (y/n): ")
    if response.lower() == 'y':
        create_sample_data()
    else:
        print("Skipping sample data creation.")
    
    print("\n" + "=" * 60)
    print("Database initialization complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
