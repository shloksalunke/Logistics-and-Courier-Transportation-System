"""
Test and verify the agent assignment fix
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.config.database import SessionLocal

db = SessionLocal()

print("\n" + "="*70)
print("🔧 VERIFYING AGENT ASSIGNMENT FIX")
print("="*70)

# Test 1: Get agents and their IDs
print("\n[1/4] Checking agents data...")
agents = db.execute(text("""
    SELECT user_id, agent_id, name, availability_status
    FROM user_account u
    JOIN delivery_agent da ON u.user_id = da.agent_id
    LIMIT 5
""")).fetchall()

print(f"Found {len(agents)} agents:")
for user_id, agent_id, name, status in agents:
    print(f"       user_id={user_id}, agent_id={agent_id}, name={name}, status={status}")

# Test 2: Check what get_agents() returns
print("\n[2/4] Simulating get_agents() response...")
from app.services.admin_service import get_agents
agents_response = get_agents(db)
print(f"get_agents() returns {len(agents_response)} agents:")
if agents_response:
    sample_agent = agents_response[0]
    print(f"\nSample agent keys: {list(sample_agent.keys())}")
    print(f"  agent_id: {sample_agent.get('agent_id')}") 
    print(f"  name: {sample_agent.get('name')}")
    print(f"  status: {sample_agent.get('status')}")

# Test 3: Check a specific available agent
print("\n[3/4] Finding an AVAILABLE agent...")
available = db.execute(text("""
    SELECT user_id as agent_id, name FROM user_account u
    JOIN delivery_agent da ON u.user_id = da.agent_id
    WHERE da.availability_status = 'AVAILABLE'
    LIMIT 1
""")).first()

if available:
    print(f"✓ Found available agent: ID={available[0]}, Name={available[1]}")
    
    # Test 4: Check pending shipments
    print("\n[4/4] Checking pending shipments...")
    shipments = db.execute(text("""
        SELECT shipment_id, customer_id, destination_city, status
        FROM shipment
        WHERE status = 'PENDING'
        LIMIT 1
    """)).first()
    
    if shipments:
        print(f"✓ Found pending shipment: ID={shipments[0]}, Destination={shipments[2]}")
        
        # Test 5: Verify vehicle available
        vehicles = db.execute(text("""
            SELECT vehicle_id, registration_no, status FROM vehicle
            WHERE status = 'ACTIVE'
            LIMIT 1
        """)).first()
        
        if vehicles:
            print(f"✓ Found active vehicle: ID={vehicles[0]}, Reg={vehicles[1]}")
            
            routes = db.execute(text("""
                SELECT route_id FROM route LIMIT 1
            """)).first()
            
            if routes:
                print(f"✓ Found route: ID={routes[0]}")
                
                print("\n" + "="*70)
                print("✅ TEST RESULTS:")
                print("="*70)
                print(f"\n✓ Agent ID: {available[0]}")
                print(f"✓ Agent Name: {available[1]}")
                print(f"✓ Shipment ID: {shipments[0]}")
                print(f"✓ Vehicle ID: {vehicles[0]}")
                print(f"✓ Route ID: {routes[0]}")
                print(f"\nYou can now use these IDs for assignment!")
                print(f"\nExpected assignment to work with:")
                print(f"  shipment_id: {shipments[0]}")
                print(f"  agent_id: {available[0]}")
                print(f"  vehicle_id: {vehicles[0]}")
                print(f"  route_id: {routes[0]}")
else:
    print("✗ No available agents found!")

print("\n" + "="*70 + "\n")

db.close()
