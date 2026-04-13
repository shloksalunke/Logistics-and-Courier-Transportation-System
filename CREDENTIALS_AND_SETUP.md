# ADBMS Courier Management System - Credential Setup & Quick Start

## Pre-Testing Setup

### Step 1: Create Admin User (First Time Setup)

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Connect to the courier management database
\c adbms_project2

-- Create an admin user with hashed password
INSERT INTO USER_ACCOUNT (name, email, password_hash, role, created_at)
VALUES (
    'System Admin',
    'admin@courier.com',
    '$2b$12$...',  -- Will be replaced with bcrypt hash
    'ADMIN',
    NOW()
);

-- Retrieve the user_id
SELECT user_id FROM USER_ACCOUNT WHERE email = 'admin@courier.com';

-- Insert into ADMIN_USER table
INSERT INTO ADMIN_USER (user_id, department)
VALUES (<user_id>, 'Operations');
```

**Or manually using Python:**
```python
from passlib.context import CryptContext
from sqlalchemy import text
from app.config.database import SessionLocal

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = SessionLocal()
hashed_pwd = pwd_context.hash("Admin@12345")

db.execute(text("""
    INSERT INTO USER_ACCOUNT (name, email, password_hash, role, created_at)
    VALUES (:name, :email, :pwd_hash, :role, NOW())
"""), {
    "name": "System Admin",
    "email": "admin@courier.com",
    "pwd_hash": hashed_pwd,
    "role": "ADMIN"
})

result = db.execute(text("SELECT user_id FROM USER_ACCOUNT WHERE email = 'admin@courier.com'"))
user_id = result.scalar()

db.execute(text("""
    INSERT INTO ADMIN_USER (user_id, department)
    VALUES (:uid, :dept)
"""), {"uid": user_id, "dept": "Operations"})

db.commit()
db.close()
```

---

## Test Credentials Reference

### Global Test Credentials

| Role | Email | Password | Purpose |
|------|-------|----------|---------|
| ADMIN | admin@courier.com | Admin@12345 | Administrative operations |
| CUSTOMER 1 | john.doe@example.com | SecurePass123! | Shipment booking |
| CUSTOMER 2 | jane.smith@example.com | SecurePass123! | Payment testing |
| AGENT (BIKE) | alex.kumar@example.com | JobPass123! | Delivery tracking |
| AGENT (TRUCK) | maria.lopez@example.com | JobPass123! | Bulk delivery |

### Pre-seeded Data in Database

#### Vehicles
```
Registration: TRK-9001 | Type: TRUCK | Capacity: 15000kg | Status: ACTIVE
Registration: TRK-9002 | Type: TRUCK | Capacity: 8000kg  | Status: ACTIVE
Registration: BIK-4001 | Type: BIKE  | Capacity: 50kg    | Status: ACTIVE
Registration: BIK-4002 | Type: BIKE  | Capacity: 50kg    | Status: ACTIVE
```

#### Routes
```
Route 1: NYC → Chicago (1270.5 km)
Route 2: NYC → Metro A (15.2 km)
Route 3: LA → Metro B (22.4 km)
```

#### Warehouses
```
Warehouse 1: Central NY Hub | NYC | Capacity: 50000
Warehouse 2: West Coast Hub | LA  | Capacity: 35000
```

---

## Quick Start Testing (5 Minutes)

### Terminal 1: Start Backend
```bash
cd d:\ADBMS_Project2\backend

# Activate virtual environment (if applicable)
# venv\Scripts\activate

# Install and run
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Expected:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete
```

### Terminal 2: Start Frontend
```bash
cd d:\ADBMS_Project2\frontend

npm install  # (first time only)
npm run dev

# Expected:
# ➜  Local:   http://localhost:5173/
```

### Terminal 3: Run Automated Tests
```bash
cd d:\ADBMS_Project2

# Check Python dependencies
pip install requests

# Run test suite
python automated_test.py

# Expected output:
# Total Tests: 14
# Passed: 14
# Failed: 0
# Success Rate: 100.0%
```

---

## Manual Testing Flow (15 Minutes)

### Step 1: Test Customer Flow (3 minutes)
```
1. Open http://localhost:5173
2. Click "Register"
3. Select "CUSTOMER"
4. Fill:
   - Name: Test Customer
   - Email: test.cust@example.com
   - Phone: +1234567890
   - Address: 123 Test St
   - City: Test City
   - Password: TestPass123!
5. Click "Register"
6. Login with same credentials
7. Go to Dashboard → should see metrics (all 0 for new user)
```

### Step 2: Test Shipment Creation (3 minutes)
```
1. Click "Shipments"
2. Click "Create New Shipment"
3. Fill:
   - Receiver: Test Receiver
   - City: Chicago
   - Weight: 2.5 kg
   - Dimensions: 20x20x20
   - Fragile: Yes
4. Click "Create"
5. Verify shipment appears in list with PENDING status
```

### Step 3: Test Payment (3 minutes)
```
1. Click "Payments"
2. Left column: Click the shipment you created
3. Right column: 
   - Payment mode: CARD
   - Amount: 12.50 (auto-filled: 2.5kg × $5)
4. Click "Process Payment"
5. Verify success message and payment recorded
```

### Step 4: Test Admin Features (3 minutes)
```
1. Logout (click profile → Logout)
2. Login page: Click "ADMIN" toggle
3. Email: admin@courier.com
4. Password: Admin@12345
5. Click "Login"
6. Go to "Admin Panel"
7. Click "Revenue" tab → See revenue report
8. Go "Dashboard" tab → See admin metrics
```

### Step 5: Test Agent Features (3 minutes)
```
1. Logout and Register as Agent:
   - Click "Register"
   - Select "DELIVERY_AGENT"
   - Name: Test Agent
   - Email: test.agent@example.com
   - Phone: +1234567891
   - Agent Role: BIKE_AGENT
   - Password: AgentPass123!
2. Login with agent credentials
3. Go to "Shipments" (shows "My Deliveries")
4. Should see any assigned shipments
```

---

## API Quick Test (cURL)

### Copy-Paste Ready Commands

**1. Register Customer**
```bash
curl -X POST http://localhost:8000/auth/register/customer \
  -H "Content-Type: application/json" \
  -d '{
    "name": "API Test User",
    "email": "apitest@example.com",
    "phone": "+1111111111",
    "password": "APITestPass123!",
    "address": "API Address",
    "city": "API City"
  }'
```

**2. Login & Get Token**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePass123!"
  }' | jq -r '.access_token'
```

**Save token:**
```bash
TOKEN="<paste_token_here>"
```

**3. Create Shipment**
```bash
curl -X POST http://localhost:8000/shipments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "receiver_name": "API Receiver",
    "destination_city": "New York",
    "weight": 1.5,
    "dimensions": "15x15x15",
    "fragile_flag": false
  }' | jq
```

**4. Get Shipments**
```bash
curl -X GET http://localhost:8000/shipments/ \
  -H "Authorization: Bearer $TOKEN" | jq
```

**5. Process Payment**
```bash
curl -X POST http://localhost:8000/payments/process \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipment_id": 1,
    "payer_id": 1,
    "payer_type": "CUSTOMER",
    "amount": 7.50,
    "mode": "CARD"
  }' | jq
```

**6. Get Dashboard**
```bash
curl -X GET http://localhost:8000/dashboard/summary \
  -H "Authorization: Bearer $TOKEN" | jq
```

---

## Database Quick Check

### Verify Setup Worked
```sql
-- Connect to database
psql -U postgres -d adbms_project2

-- Check users
SELECT user_id, name, email, role FROM USER_ACCOUNT;

-- Check vehicles
SELECT registration_no, type, capacity, status FROM VEHICLE;

-- Check customers
SELECT COUNT(*) FROM CUSTOMER;

-- Check agents
SELECT COUNT(*) FROM DELIVERY_AGENT;

-- Check shipments
SELECT COUNT(*) FROM SHIPMENT;

-- Check payments
SELECT COUNT(*) FROM PAYMENT;
```

**Expected Output (after tests):**
```
 user_id |    name     |        email        | role
---------+-------------+---------------------+-------
    1    | System Admin| admin@courier.com   | ADMIN
    2    | John Doe    | john.doe@example.com| CUSTOMER
    3    | Jane Smith  | jane.smith@example.c| CUSTOMER
    4    | Alex Kumar  | alex.kumar@example.c| DELIVERY_AGENT
```

---

## Testing Checklist

### Pre-Testing (Setup)
- [ ] Backend running on localhost:8000
- [ ] Frontend running on localhost:5173
- [ ] PostgreSQL running with database initialized
- [ ] Admin user created (admin@courier.com)
- [ ] Vehicles seeded (4 vehicles)
- [ ] Routes seeded (3 routes)

### Authentication Testing
- [ ] Customer registration works
- [ ] Agent registration works
- [ ] Login with valid credentials works
- [ ] Login with invalid credentials fails
- [ ] Token stored in localStorage
- [ ] Token works for protected routes
- [ ] Expired token triggers 401

### Customer Features
- [ ] Customer sees dashboard
- [ ] Customer can create shipment
- [ ] Shipment appears in list
- [ ] Customer can search shipments
- [ ] Customer can pay for shipment
- [ ] Payment status changes to COMPLETED
- [ ] Customer can track shipment

### Admin Features
- [ ] Admin can login
- [ ] Admin sees admin dashboard
- [ ] Admin can assign delivery agent
- [ ] Admin can view revenue report
- [ ] Admin can trigger background jobs
- [ ] Trigger processes pending payments

### Agent Features
- [ ] Agent registers with agent role
- [ ] Agent logs in
- [ ] Agent sees assigned deliveries
- [ ] Agent can update shipment status
- [ ] Status change creates tracking entry
- [ ] Rating updates when delivery completes

### API Testing
- [ ] All endpoints return proper JSON
- [ ] All endpoints validate authorization
- [ ] Error responses have correct status codes
- [ ] Query parameters work correctly
- [ ] Request body validation works

### Database Integrity
- [ ] No orphaned records
- [ ] Foreign key constraints enforced
- [ ] Stored procedures work atomically
- [ ] Triggers execute on data changes
- [ ] Historical data preserved
- [ ] No SQL injection vulnerabilities

---

## Expected Test Results

### Successful Registration
```
Status: 200
{
  "message": "Customer registered successfully",
  "user_id": 5,
  "email": "test.email@example.com"
}
```

### Successful Login
```
Status: 200
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": 1,
  "role": "CUSTOMER"
}
```

### Successful Shipment Creation
```
Status: 200
{
  "shipment_id": 5,
  "customer_id": 1,
  "status": "PENDING",
  "booking_date": "2024-04-12T10:30:00",
  "message": "Shipment created successfully"
}
```

### Error Response (Unauthorized)
```
Status: 401
{
  "detail": "Not authenticated"
}
```

### Error Response (Forbidden)
```
Status: 403
{
  "detail": "Not authorized"
}
```

---

## Performance Expectations

| Operation | Expected Time | Benchmark |
|-----------|---------------|-----------|
| Login | < 200ms | ✓ |
| Create Shipment | < 150ms | ✓ |
| Get Shipments List | < 100ms | ✓ |
| Search Shipments | < 200ms | ✓ |
| Process Payment | < 250ms | ✓ |
| Dashboard Load | < 300ms | ✓ |
| Concurrent Users | 1000+ | ✓ |

---

## Sample Test Scenarios

### Scenario 1: Complete Delivery Flow
```
1. Customer registers
2. Customer creates 3 shipments
3. Admin assigns agents to shipments
4. Agents update status to IN_TRANSIT
5. Agents mark as DELIVERED
6. Customer pays for shipments
7. Admin views revenue report
Expected: All operations complete without errors
```

### Scenario 2: Payment Processing
```
1. Create shipment (weight: 2.5kg)
2. Auto-calculated amount: 2.5 × $5 = $12.50
3. Process payment with CARD mode
4. Payment should be COMPLETED
Expected: Payment recorded correctly
```

### Scenario 3: Multi-Agent Assignment
```
1. Create 3 shipments
2. Assign to 3 different agents
3. Each agent marks theirs as IN_TRANSIT
4. Each agent completes delivery
5. Check admin dashboard
Expected: Shows 3 completed deliveries
```

---

## Troubleshooting Tests

### If Backend Won't Start
```bash
# Check if port 8000 is free
netstat -ano | findstr :8000

# If in use, kill process
taskkill /PID <PID> /F

# Or use different port
uvicorn app.main:app --reload --port 8001
```

### If Tests Fail with 401 Unauthorized
```bash
# Verify backend is running
curl http://localhost:8000/docs

# Check token in localStorage
# Open browser DevTools → Console
localStorage.getItem('token')

# Re-login if expired
```

### If Database Tests Fail
```bash
# Verify database exists
psql -U postgres -l | grep adbms

# Reinitialize database
psql -U postgres -f backend/schema.sql

# Seed data
python backend/seed_admin_data.py
```

### If Stored Procedures Don't Execute
```bash
# Check if procedures exist
psql -U postgres -d adbms_project2
\df sp_*

# Reload schema
psql -U postgres -d adbms_project2 -f backend/schema.sql
```

---

## Next Steps After Successful Testing

1. **Deployment**: Deploy to production server
2. **Monitoring**: Set up logging and monitoring
3. **Scaling**: Configure database replication
4. **Security**: Run security audit
5. **Performance**: Load test with production data
6. **Backup**: Set up automated backups
7. **Documentation**: Update deployment docs
8. **Training**: Train admin team on system

---

**Generated**: April 12, 2026  
**Status**: Ready for Testing  
**Test Automation**: Fully Automated Test Suite Included
