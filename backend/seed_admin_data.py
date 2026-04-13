from sqlalchemy import text
from app.config.database import SessionLocal

def seed_db():
    db = SessionLocal()
    try:
        # Check if vehicles exist
        result = db.execute(text("SELECT COUNT(*) FROM VEHICLE")).scalar()
        if result == 0:
            print("Seeding VEHICLES...")
            db.execute(text("""
                INSERT INTO VEHICLE (registration_no, type, capacity, status) VALUES 
                ('TRK-9001', 'TRUCK', 15000.00, 'ACTIVE'),
                ('TRK-9002', 'TRUCK', 8000.00, 'ACTIVE'),
                ('BIK-4001', 'BIKE', 50.00, 'ACTIVE'),
                ('BIK-4002', 'BIKE', 50.00, 'ACTIVE')
            """))
            print("Successfully inserted 4 Vehicles.")
        
        # Check if routes exist
        result = db.execute(text("SELECT COUNT(*) FROM ROUTE")).scalar()
        if result == 0:
            print("Seeding ROUTES...")
            db.execute(text("""
                INSERT INTO ROUTE (origin, destination, distance_km) VALUES 
                ('Main Warehouse NYC', 'Downtown Chicago', 1270.50),
                ('Main Warehouse NYC', 'Local Metro A', 15.20),
                ('Regional Hub LA', 'Local Metro B', 22.40)
            """))
            print("Successfully inserted 3 Routes.")
        
        # Check if warehouses exist (Warehouse Procedure uses this)
        result = db.execute(text("SELECT COUNT(*) FROM WAREHOUSE")).scalar()
        if result == 0:
            print("Seeding WAREHOUSES...")
            db.execute(text("""
                INSERT INTO WAREHOUSE (name, city, address, capacity) VALUES 
                ('Central NY Hub', 'New York', '100 Industrial Parkway', 50000),
                ('West Coast Hub', 'Los Angeles', '244 Pacific Ave', 35000)
            """))
            print("Successfully inserted 2 Warehouses.")
            
        db.commit()
        print("SEEDING COMPLETE!")
    except Exception as e:
        print(f"Error seeding db: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
