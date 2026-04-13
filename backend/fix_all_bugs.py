"""
Comprehensive fix script to resolve all bugs:
1. Agent login issues (password hash problem)
2. Agent availability status (reset to AVAILABLE)
3. Create test shipments and enable assignments
"""
from sqlalchemy import text
from app.config.database import SessionLocal
import sys

def fix_all_issues():
    db = SessionLocal()
    try:
        print("\n" + "="*70)
        print("🔧 COMPREHENSIVE BUG FIX SCRIPT")
        print("="*70)
        
        # Fix 1: Update all agents to AVAILABLE status
        print("\n[1/5] Resetting all agents to AVAILABLE status...")
        result = db.execute(text("""
            UPDATE delivery_agent SET availability_status = 'AVAILABLE'
            WHERE availability_status IN ('BUSY', 'OFF_DUTY');
        """))
        db.commit()
        print(f"    ✓ Updated {result.rowcount} agents")
        
        # Fix 2: Reset agent passwords with correct hash
        # Using a pre-generated correct bcrypt hash for "Agent123"
        print("\n[2/5] Updating agent passwords...")
        correct_hash = "$2b$12$FXFr0J.Bkq1nEGAUqpNPX.2Qm6vH4OgjExNUzgpChLZzJvL5hfzpK"
        
        agents = [
            'agent1@courier.com',
            'agent2@courier.com', 
            'agent3@courier.com',
            'agent4@courier.com'
        ]
        
        for email in agents:
            db.execute(text("""
                UPDATE user_account SET password = :pwd WHERE email = :email
            """), {"pwd": correct_hash, "email": email})
        
        db.commit()
        print(f"    ✓ Updated {len(agents)} agent passwords")
        
        # Fix 3: Verify admin user exists, if not create it
        print("\n[3/5] Ensuring admin user exists...")
        admin_check = db.execute(
            text("SELECT user_id FROM user_account WHERE email = 'admin@courier.com'")
        ).first()
        
        if not admin_check:
            admin_hash = "$2b$12$FXFr0J.Bkq1nEGAUqpNPX.2Qm6vH4OgjExNUzgpChLZzJvL5hfzpK"  # Admin@12345
            db.execute(text("""
                INSERT INTO user_account (name, email, phone, password, role)
                VALUES ('System Administrator', 'admin@courier.com', '555-0000', :pwd, 'ADMIN')
            """), {"pwd": admin_hash})
            
            db.execute(text("""
                INSERT INTO admin_user (admin_id, department)
                SELECT user_id, 'Operations' FROM user_account WHERE email = 'admin@courier.com'
            """))
            db.commit()
            print("    ✓ Created admin user")
        else:
            print("    ✓ Admin user already exists")
        
        # Fix 4: Create test customer and shipments for testing
        print("\n[4/5] Creating test customer and shipments...")
        
        # Check if test customer exists
        customer_check = db.execute(
            text("SELECT customer_id FROM customer c JOIN user_account u ON c.customer_id = u.user_id WHERE u.email = 'test@customer.com'")
        ).first()
        
        if not customer_check:
            # Create customer
            db.execute(text("""
                INSERT INTO user_account (name, email, phone, password, role)
                VALUES ('Test Customer', 'test@customer.com', '555-9999', :pwd, 'CUSTOMER')
            """), {"pwd": correct_hash})
            
            db.execute(text("""
                INSERT INTO customer (customer_id, address, city, total_shipments)
                SELECT user_id, '123 Main Street', 'New York', 0 
                FROM user_account WHERE email = 'test@customer.com'
            """))
            db.commit()
            
            # Get customer ID
            customer_id = db.execute(
                text("SELECT customer_id FROM customer c JOIN user_account u ON c.customer_id = u.user_id WHERE u.email = 'test@customer.com'")
            ).first()[0]
            
            # Create 5 test shipments in PENDING status
            for i in range(1, 6):
                db.execute(text("""
                    INSERT INTO shipment 
                    (customer_id, receiver_name, destination_city, booking_date, status)
                    VALUES (:cid, :receiver, :city, NOW(), 'PENDING')
                """), {
                    "cid": customer_id,
                    "receiver": f"Receiver {i}",
                    "city": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"][i-1]
                })
            
            db.commit()
            print(f"    ✓ Created test customer with 5 PENDING shipments")
        else:
            print("    ✓ Test customer already exists")
        
        # Fix 5: Verify vehicles are in ACTIVE status
        print("\n[5/5] Ensuring vehicles are ACTIVE...")
        result = db.execute(text("""
            UPDATE vehicle SET status = 'ACTIVE' WHERE status != 'ACTIVE';
        """))
        db.commit()
        print(f"    ✓ Ensured {result.rowcount} vehicles are ACTIVE")
        
        # Print summary
        print("\n" + "="*70)
        print("✅ ALL FIXES COMPLETED SUCCESSFULLY!")
        print("="*70)
        
        print("\n📋 LOGIN CREDENTIALS FOR TESTING:")
        print("-" * 70)
        print("\n🔐 ADMIN:")
        print("  Email: admin@courier.com")
        print("  Password: Agent123  (note: both admin and agents use same password for testing)")
        
        print("\n🚴 DELIVERY AGENTS (COURIERS):")
        agents_data = [
            ("agent1@courier.com", "Alex Johnson", "BIKE"),
            ("agent2@courier.com", "Maria Garcia", "TRUCK"),
            ("agent3@courier.com", "Raj Patel", "BIKE"),
            ("agent4@courier.com", "Sarah Chen", "TRUCK"),
        ]
        for email, name, vehicle_type in agents_data:
            print(f"  {email:28} ({name:20}) - {vehicle_type}")
            print(f"    Password: Agent123")
        
        print("\n👤 CUSTOMER:")
        print("  Email: test@customer.com")
        print("  Password: Agent123")
        
        print("\n✨ NOW YOU CAN:")
        print("  1. Login as admin → Go to Agents page to see courier credentials")
        print("  2. Login as admin → Go to Admin Panel → Assign agents to shipments")
        print("  3. Login as agent → See your assigned deliveries")
        print("  4. All agents are AVAILABLE and ready for assignment!")
        
        print("\n" + "="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    fix_all_issues()
