"""
Seed dummy agents with credentials for demo purposes
"""
from sqlalchemy import text
from app.config.database import SessionLocal
from app.utils.security import get_password_hash
from app.models.enums import UserRole, AgentRole

def seed_dummy_agents():
    db = SessionLocal()
    try:
        # Define dummy agents
        dummy_agents = [
            {
                "name": "Alex Johnson",
                "email": "agent1@courier.com",
                "phone": "555-0101",
                "password": "Agent123",
                "agent_role": "BIKE",
                "bike_license_no": "DL-BIKE-2024-001",
                "max_load_small": 50.0,
            },
            {
                "name": "Maria Garcia",
                "email": "agent2@courier.com",
                "phone": "555-0102",
                "password": "Agent123",
                "agent_role": "TRUCK",
                "truck_license_no": "DL-TRUCK-2024-001",
                "heavy_capacity": 15000.0,
            },
            {
                "name": "Raj Patel",
                "email": "agent3@courier.com",
                "phone": "555-0103",
                "password": "Agent123",
                "agent_role": "BIKE",
                "bike_license_no": "DL-BIKE-2024-002",
                "max_load_small": 50.0,
            },
            {
                "name": "Sarah Chen",
                "email": "agent4@courier.com",
                "phone": "555-0104",
                "password": "Agent123",
                "agent_role": "TRUCK",
                "truck_license_no": "DL-TRUCK-2024-002",
                "heavy_capacity": 8000.0,
            },
        ]
        
        for agent_data in dummy_agents:
            # Check if agent already exists
            existing = db.execute(
                text("SELECT user_id FROM user_account WHERE email = :email"),
                {"email": agent_data["email"]}
            ).first()
            
            if existing:
                print(f"Agent {agent_data['email']} already exists, skipping...")
                continue
            
            # Hash password
            hashed_password = get_password_hash(agent_data["password"])
            
            # Insert into user_account
            db.execute(text("""
                INSERT INTO user_account (name, email, phone, password, role, created_at)
                VALUES (:name, :email, :phone, :password, :role, NOW())
            """), {
                "name": agent_data["name"],
                "email": agent_data["email"],
                "phone": agent_data["phone"],
                "password": hashed_password,
                "role": "DELIVERY_AGENT"
            })
            
            # Get the user_id
            user_result = db.execute(
                text("SELECT user_id FROM user_account WHERE email = :email"),
                {"email": agent_data["email"]}
            ).first()
            user_id = user_result[0]
            
            # Insert into delivery_agent
            db.execute(text("""
                INSERT INTO delivery_agent (agent_id, role, availability_status, total_deliveries, rating)
                VALUES (:agent_id, :role, 'AVAILABLE', 0, 0.00)
            """), {
                "agent_id": user_id,
                "role": agent_data["agent_role"]
            })
            
            # Insert vehicle-specific details
            if agent_data["agent_role"] == "BIKE":
                db.execute(text("""
                    INSERT INTO bike_agent (agent_id, bike_license_no, max_load_small)
                    VALUES (:agent_id, :license_no, :max_load)
                """), {
                    "agent_id": user_id,
                    "license_no": agent_data["bike_license_no"],
                    "max_load": agent_data["max_load_small"]
                })
            else:  # TRUCK
                db.execute(text("""
                    INSERT INTO truck_agent (agent_id, truck_license_no, heavy_capacity)
                    VALUES (:agent_id, :license_no, :capacity)
                """), {
                    "agent_id": user_id,
                    "license_no": agent_data["truck_license_no"],
                    "capacity": agent_data["heavy_capacity"]
                })
            
            print(f"✓ Created agent: {agent_data['name']} ({agent_data['email']})")
        
        db.commit()
        print("\n✓ DUMMY AGENTS SEEDED SUCCESSFULLY!")
        print("\nDummy Agent Credentials:")
        print("-" * 60)
        for i, agent in enumerate(dummy_agents, 1):
            print(f"\nAgent {i}: {agent['name']}")
            print(f"  Email: {agent['email']}")
            print(f"  Password: {agent['password']}")
            print(f"  Type: {agent['agent_role']}")
        
    except Exception as e:
        print(f"✗ Error seeding agents: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_dummy_agents()
