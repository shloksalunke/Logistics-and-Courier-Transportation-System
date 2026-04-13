"""
Seed dummy agents using raw SQL inserts with pre-hashed passwords
"""
from sqlalchemy import text
from app.config.database import SessionLocal

def seed_dummy_agents_simple():
    db = SessionLocal()
    try:
        # Pre-hashed password for "Agent123" using bcrypt
        # You can regenerate this using: from passlib.context import CryptContext; CryptContext(schemes=["bcrypt"]).hash("Agent123")
        hashed_pwd = "$2b$12$R9h31cIPz0yO8w5P7VZ2dONPKH.bhZyM6j3A8X.6eZ1Q3VxXF.XCq"
        
        dummy_agents = [
            ("Alex Johnson", "agent1@courier.com", "555-0101", "BIKE_AGENT", "DL-BIKE-2024-001", 50.0, None),
            ("Maria Garcia", "agent2@courier.com", "555-0102", "TRUCK_AGENT", "DL-TRUCK-2024-001", None, 15000.0),
            ("Raj Patel", "agent3@courier.com", "555-0103", "BIKE_AGENT", "DL-BIKE-2024-002", 50.0, None),
            ("Sarah Chen", "agent4@courier.com", "555-0104", "TRUCK_AGENT", "DL-TRUCK-2024-002", None, 8000.0),
        ]
        
        for name, email, phone, agent_type, license_no, bike_capacity, truck_capacity in dummy_agents:
            # Check if email already exists
            existing = db.execute(
                text("SELECT user_id FROM user_account WHERE email = :email"),
                {"email": email}
            ).first()
            
            if existing:
                print(f"✓ Agent {email} already exists")
                continue
            
            # Insert user_account
            db.execute(text("""
                INSERT INTO user_account (name, email, phone, password, role)
                VALUES (:name, :email, :phone, :password, 'DELIVERY_AGENT')
            """), {
                "name": name,
                "email": email,
                "phone": phone,
                "password": hashed_pwd
            })
            
            # Get user_id
            user_result = db.execute(
                text("SELECT user_id FROM user_account WHERE email = :email"),
                {"email": email}
            ).first()
            user_id = user_result[0]
            
            # Insert delivery_agent
            db.execute(text("""
                INSERT INTO delivery_agent (agent_id, role, availability_status, total_deliveries, rating)
                VALUES (:agent_id, :role, 'AVAILABLE', 0, 0.00)
            """), {
                "agent_id": user_id,
                "role": agent_type
            })
            
            # Insert vehicle-specific details
            if agent_type == "BIKE_AGENT":
                db.execute(text("""
                    INSERT INTO bike_agent (agent_id, bike_license_no, max_load_small)
                    VALUES (:agent_id, :license_no, :max_load)
                """), {
                    "agent_id": user_id,
                    "license_no": license_no,
                    "max_load": bike_capacity
                })
            else:  # TRUCK_AGENT
                db.execute(text("""
                    INSERT INTO truck_agent (agent_id, truck_license_no, heavy_capacity)
                    VALUES (:agent_id, :license_no, :capacity)
                """), {
                    "agent_id": user_id,
                    "license_no": license_no,
                    "capacity": truck_capacity
                })
            
            print(f"✓ Created agent: {name} ({email})")
        
        db.commit()
        
        print("\n" + "="*60)
        print("✅ DUMMY AGENTS SEEDED SUCCESSFULLY!")
        print("="*60)
        print("\n📋 AGENT CREDENTIALS FOR TESTING:")
        print("-" * 60)
        for name, email, phone, agent_type, _, _, _ in dummy_agents:
            print(f"\nName: {name}")
            print(f"Email: {email}")
            print(f"Password: Agent123")
            print(f"Type: {'🚴 BIKE' if agent_type == 'BIKE_AGENT' else '🚚 TRUCK'}")
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"❌ Error seeding agents: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_dummy_agents_simple()
