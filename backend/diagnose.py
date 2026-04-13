"""
Diagnose authentication and assign issues
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.config.database import SessionLocal

db = SessionLocal()

print("\n📋 PASSWORD & AUTHENTICATION DIAGNOSTICS:")
print("="*70)

# Check password hashes
print("\n1. Stored Password Hashes:")
agents = db.execute(text("SELECT email, password FROM user_account WHERE role = 'DELIVERY_AGENT' LIMIT 3")).fetchall()
for email, pwd_hash in agents:
    print(f"  {email}")
    print(f"    Hash: {pwd_hash[:50]}...")
    print(f"    Starts with: {pwd_hash[:3]}")
    print(f"    Length: {len(pwd_hash)}")

# Check admin password
print("\n2. Admin Password:")
admin = db.execute(text("SELECT email, password FROM user_account WHERE email = 'admin@courier.com'")).first()
if admin:
    print(f"  {admin[0]}")
    print(f"    Hash: {admin[1][:50]}...")
    print(f"    Starts with: {admin[1][:3]}")

# Check if agents can be assigned
print("\n3. Agent Availability Check:")
agents_available = db.execute(text("""
    SELECT agent_id, availability_status FROM delivery_agent WHERE availability_status = 'AVAILABLE'
""")).fetchall()
print(f"  Available agents: {len(agents_available)}")

#Check shipments
print("\n4. Shipment & Assignment Check:")
pending_shipments = db.execute(text("SELECT COUNT(*) FROM shipment WHERE status = 'PENDING'")).scalar()
print(f"  Pending shipments: {pending_shipments}")

assignments = db.execute(text("SELECT COUNT(*) FROM delivery_assignment")).scalar()
print(f"  Total assignments: {assignments}")

# Check vehicles
print("\n5. Vehicle Check:")
vehicles = db.execute(text("SELECT COUNT(*) FROM vehicle WHERE status = 'ACTIVE'")).scalar()
print(f"  Active vehicles: {vehicles}")

print("\n" + "="*70)

db.close()

print("\n✅ SYSTEM STATUS:")
print("-" * 70)
if len(agents_available) > 0 and pending_shipments > 0 and vehicles > 0:
    print("✓ System is ready for agent assignment!")
    print("\n🎯 TO TEST:")
    print("  1. Login with admin@courier.com / Admin@12345")
    print("  2. Navigate to 'Agents' page to see all couriers")
    print("  3. Login again as agent1@courier.com / Agent123") 
    print("  4. You should see agent dashboard")
    print("  5. Go back to admin -> Admin Panel")
    print("  6. Assign agents to pending shipments")
else:
    print("⚠ System needs fixes!")
    
print("\n" + "="*70 + "\n")
