from app.config.database import SessionLocal
from app.models.users import UserAccount, DeliveryAgent
from app.models.enums import UserRole
import bcrypt

db = SessionLocal()

# Get all agents
agents = db.query(UserAccount).join(DeliveryAgent, UserAccount.user_id == DeliveryAgent.agent_id).filter(UserAccount.role == UserRole.DELIVERY_AGENT).all()

# Hash the password correctly using bcrypt
default_password = "Agent123"
# Generate salt and hash
hashed = bcrypt.hashpw(default_password.encode('utf-8'), bcrypt.gensalt(rounds=12))

print("RESETTING ALL AGENT PASSWORDS TO: Agent123")
print("=" * 70)

for agent_user in agents:
    agent_user.password = hashed.decode('utf-8')
    db.add(agent_user)
    print(f"✓ Agent {agent_user.user_id}: {agent_user.name} ({agent_user.email})")

db.commit()
db.close()

print("\n" + "=" * 70)
print("✅ ALL AGENT PASSWORDS RESET SUCCESSFULLY!")
print("\nNow you can login with:")
print("  Password: Agent123")
