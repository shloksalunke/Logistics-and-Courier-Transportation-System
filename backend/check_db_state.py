"""
Check and fix database issues
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text, create_engine
from sqlalchemy.orm import sessionmaker
from app.config.settings import settings

engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

print("\n📊 CURRENT DATABASE STATE:")
print("="*70)

# Check admin
try:
    admin = db.execute(text("SELECT user_id, name, email FROM user_account WHERE role = 'ADMIN' LIMIT 1")).first()
    print(f"\nAdmin user: {admin}")
except Exception as e:
    print(f"\nAdmin check error: {e}")

# Check agents
try:
    agents = db.execute(text("SELECT user_id, name, email FROM user_account WHERE role = 'DELIVERY_AGENT' ORDER BY user_id LIMIT 10")).fetchall()
    print(f"\nDelivery Agents ({len(agents)}):")
    for a in agents:
        print(f"  - {a[1]} ({a[2]})")
except Exception as e:
    print(f"\nAgent check error: {e}")

# Check agent availability
try:
    avail = db.execute(text("SELECT availability_status, COUNT(*) as cnt FROM delivery_agent GROUP BY availability_status")).fetchall()
    print(f"\nAgent Availability Status:")
    for status, count in avail:
        print(f"  - {status}: {count}")
except Exception as e:
    print(f"\nAvailability check error: {e}")

# Check shipments
try:
    shipments = db.execute(text("SELECT status, COUNT(*) as cnt FROM shipment GROUP BY status")).fetchall()
    print(f"\nShipment Status Count:")
    for status, count in shipments:
        print(f"  - {status}: {count}")
except Exception as e:
    print(f"\nShipment check error: {e}")

# Check customers
try:
    customers = db.execute(text("SELECT COUNT(*) FROM customer")).scalar()
    print(f"\nTotal Customers: {customers}")
except Exception as e:
    print(f"\nCustomer check error: {e}")

# Check vehicles
try:
    vehicles = db.execute(text("SELECT status, COUNT(*) as cnt FROM vehicle GROUP BY status")).fetchall()
    print(f"\nVehicle Status:")
    for status, count in vehicles:
        print(f"  - {status}: {count}")
except Exception as e:
    print(f"\nVehicle check error: {e}")

print("\n" + "="*70)
db.close()
