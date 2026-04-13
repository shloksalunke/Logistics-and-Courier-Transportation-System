"""
Generate and store correct password hashes
"""
import sys
sys.path.insert(0, '.')

import bcrypt
from sqlalchemy import text
from app.config.database import SessionLocal

db = SessionLocal()

print("\n🔐 GENERATING CORRECT PASSWORD HASHES:")
print("="*70)

# Generate hashes using bcrypt directly
agent_password = "Agent123"
admin_password = "Admin@12345"

print(f"\nGenerating hash for: {agent_password}")
agent_hash_bytes = bcrypt.hashpw(agent_password.encode('utf-8'), bcrypt.gensalt(rounds=12))
agent_hash = agent_hash_bytes.decode('utf-8')
print(f"Generated: {agent_hash}")

print(f"\nGenerating hash for: {admin_password}")
admin_hash_bytes = bcrypt.hashpw(admin_password.encode('utf-8'), bcrypt.gensalt(rounds=12))
admin_hash = admin_hash_bytes.decode('utf-8')
print(f"Generated: {admin_hash}")

# Test verification
print("\n✓ Testing verification:")
verify_result = bcrypt.checkpw(agent_password.encode('utf-8'), agent_hash_bytes)
print(f"  Agent123 verification: {verify_result}")

verify_admin = bcrypt.checkpw(admin_password.encode('utf-8'), admin_hash_bytes)
print(f"  Admin@12345 verification: {verify_admin}")

if verify_result and verify_admin:
    print("\n✅ Hashes verified! Updating database...")
    
    # Update all agent passwords
    agents = [
        'agent1@courier.com',
        'agent2@courier.com',
        'agent3@courier.com',
        'agent4@courier.com',
        'courier@transit.com',
        'test.general@example.com',
        'test.general.first@example.com'
    ]
    
    for email in agents:
        db.execute(text("""
            UPDATE user_account SET password = :pwd WHERE email = :email
        """), {"pwd": agent_hash, "email": email})
        print(f"  ✓ Updated {email}")
    
    # Update admin password
    db.execute(text("""
        UPDATE user_account SET password = :pwd WHERE email = 'admin@courier.com'
    """), {"pwd": admin_hash})
    print(f"  ✓ Updated admin@courier.com")
    
    db.commit()
    
    print("\n" + "="*70)
    print("✅ ALL PASSWORDS UPDATED SUCCESSFULLY!")
    print("="*70)
    
    print("\n📋 USE THESE CREDENTIALS:")
    print("-" * 70)
    print("\nADMIN:")
    print(f"  Email: admin@courier.com")
    print(f"  Password: {admin_password}")
    
    print("\nAGENTS (COURIERS):")
    print(f"  Email: agent1@courier.com (Alex Johnson - BIKE)")
    print(f"  Email: agent2@courier.com (Maria Garcia - TRUCK)")
    print(f"  Email: agent3@courier.com (Raj Patel - BIKE)")
    print(f"  Email: agent4@courier.com (Sarah Chen - TRUCK)")
    print(f"  Password: {agent_password} (for all agents)")
    
    print("\n" + "="*70 + "\n")
    
else:
    print("\n✗ Verification failed!")
    
db.close()
