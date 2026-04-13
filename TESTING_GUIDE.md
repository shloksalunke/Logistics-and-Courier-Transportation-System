# ADBMS Courier Management System - Complete Testing Guide

**Date**: April 12, 2026  
**Full-Stack Testing Walkthrough with Credentials & Screenshots**

---

## Table of Contents
1. [Prerequisites & Setup](#prerequisites--setup)
2. [Test Credentials](#test-credentials)
3. [Testing Customer Features](#testing-customer-features)
4. [Testing Admin Features](#testing-admin-features)
5. [Testing Delivery Agent Features](#testing-delivery-agent-features)
6. [API Testing with cURL](#api-testing-with-curl)
7. [Database Verification](#database-verification)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites & Setup

### Step 1: Backend Setup
```bash
# Navigate to backend directory
cd d:\ADBMS_Project2\backend

# Install dependencies
pip install -r requirements.txt

# Initialize database (if not already done)
psql -U postgres -f schema.sql

# Seed initial data (vehicles, routes, warehouses)
python seed_admin_data.py

# Start backend server
uvicorn app.main:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 2: Frontend Setup
```bash
# In new terminal - Navigate to frontend directory
cd d:\ADBMS_Project2\frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

**Expected Output:**
```
VITE v8.0.4 ready in XXX ms

➜  Local:   http://localhost:5173/
```

### Step 3: Verify API Documentation
- Open browser: http://localhost:8000/docs
- You should see interactive Swagger API documentation

---

## Test Credentials

### Admin Credentials (Pre-created or create manually)
```
Role: ADMIN
Email: admin@courier.com
Password: Admin@12345
```

### Test Customers (Register via Frontend or API)
| Name | Email | Password | Purpose |
|------|-------|----------|---------|
| John Doe | john.doe@example.com | SecurePass123! | Customer shipping |
| Jane Smith | jane.smith@example.com | SecurePass123! | Customer tracking |
| Bob Wilson | bob.wilson@example.com | SecurePass123! | Customer payments |

### Test Delivery Agents (Register via Frontend/API)
| Name | Email | Password | Agent Type | Vehicle |
|------|-------|----------|-----------|---------|
| Alex Kumar | alex.kumar@example.com | JobPass123! | BIKE_AGENT | BIK-4001 |
| Maria Lopez | maria.lopez@example.com | JobPass123! | TRUCK_AGENT | TRK-9001 |
| Chris Chen | chris.chen@example.com | JobPass123! | BIKE_AGENT | BIK-4002 |

### Pre-seeded Data (Database)
```
Vehicles:
- TRK-9001: Truck, 15000kg capacity, ACTIVE
- TRK-9002: Truck, 8000kg capacity, ACTIVE
- BIK-4001: Bike, 50kg capacity, ACTIVE
- BIK-4002: Bike, 50kg capacity, ACTIVE

Routes:
- NYC → Chicago (1270.5 km)
- NYC → Metro A (15.2 km)
- LA → Metro B (22.4 km)

Warehouses:
- Central NY Hub (50000 capacity)
- West Coast Hub (35000 capacity)
```

---

## Testing Customer Features

### Feature 1: Customer Registration

#### Test 1.1: Register via Frontend
**Steps:**
1. Open browser: http://localhost:5173
2. Click "Register" button
3. Select "CUSTOMER" from dropdown (default)
4. Fill form:
   - Name: `John Doe`
   - Email: `john.doe@example.com`
   - Phone: `+12025551234`
   - Address: `123 Main Street`
   - City: `New York`
   - Password: `SecurePass123!`
5. Click "Register"

**Expected Result:**
✅ User redirected to login page
✅ Success message appears
✅ User data stored in database

**Database Verification:**
```sql
SELECT * FROM USER_ACCOUNT WHERE email = 'john.doe@example.com';
SELECT * FROM CUSTOMER WHERE user_id = <returned_id>;
```

---

### Feature 2: Customer Login

#### Test 2.1: Login with Valid Credentials
**Steps:**
1. On Login page, enter:
   - Email: `john.doe@example.com`
   - Password: `SecurePass123!`
   - User Type: `CUSTOMER` (toggle button)
2. Click "Login"

**Expected Result:**
✅ Redirected to Dashboard
✅ User name displayed in top-right
✅ Token stored in localStorage
✅ Menu shows: Dashboard | Shipments | Payments

**Browser Console - Check localStorage:**
```javascript
// Open DevTools → Console → Type:
localStorage.getItem('userRole')  // Should return: CUSTOMER
localStorage.getItem('userId')    // Should return: numeric ID
localStorage.getItem('token')     // Should return: JWT token (long string)
```

#### Test 2.2: Login with Invalid Credentials
**Steps:**
1. Enter wrong password: `WrongPassword123`
2. Click "Login"

**Expected Result:**
❌ Error message: "Invalid email or password"
❌ User remains on login page
❌ localStorage remains empty

---

### Feature 3: Customer Dashboard

#### Test 3.1: View Customer Dashboard
**After Logging In as Customer**

**Steps:**
1. Click "Dashboard" menu item
2. Observe statistics displayed

**Expected Dashboard Displays:**
```
┌─────────────────────────────────────┐
│ CUSTOMER DASHBOARD                  │
├─────────────────────────────────────┤
│ Total Shipments: [number]           │
│ Active Shipments: [number]          │
│ Completed Deliveries: [number]      │
│ Pending Payments: [number]          │
└─────────────────────────────────────┘
```

**Expected Result:**
✅ All metrics display (initially 0 for new user)
✅ System logs pagination works
✅ Refresh button updates data
✅ Data retrieved from `/dashboard/summary` API

---

### Feature 4: Create Shipment

#### Test 4.1: Create Shipment via Frontend
**Steps:**
1. Go to "Shipments" page
2. Click "Create New Shipment" button
3. Fill form:
   ```
   Receiver Name: Jane Smith
   Destination City: Los Angeles
   Weight: 2.5 (kg)
   Dimensions: 30x20x15 (cm)
   Fragile: ✓ (checked)
   ```
4. Click "Create Shipment"

**Expected Result:**
✅ Shipment created successfully
✅ New shipment appears in list with status: PENDING
✅ Shipment ID displayed
✅ Toast notification: "Shipment created successfully"

**Database Verification:**
```sql
SELECT * FROM SHIPMENT WHERE customer_id = <customer_id> ORDER BY booking_date DESC LIMIT 1;
SELECT * FROM PACKAGE WHERE shipment_id = <shipment_id>;
SELECT * FROM TRACKING WHERE shipment_id = <shipment_id>;
```

---

### Feature 5: Search & View Shipments

#### Test 5.1: Search Shipments
**Steps:**
1. Go to "Shipments" page
2. In search field, type destination or shipment details
3. Click "Search"

**Expected Result:**
✅ Filtered shipment list appears
✅ Only matching shipments displayed
✅ Empty state shown if no matches

#### Test 5.2: View Shipment Details
**Steps:**
1. Click on any shipment card
2. Observe detailed information:
   - Shipment ID, Booking Date
   - Receiver Name, City
   - Weight, Dimensions, Fragile status
   - Current Status (PENDING/IN_TRANSIT/DELIVERED)
   - Tracking History

**Expected Result:**
✅ All shipment details visible
✅ Tracking history shows location updates
✅ Status color-coded (Red: PENDING, Yellow: IN_TRANSIT, Green: DELIVERED)

---

### Feature 6: Process Payment

#### Test 6.1: Make Payment for Shipment
**Steps:**
1. Go to "Payments" page
2. **Left Column:** Select shipment from list
   - Click on shipment to select
3. **Right Column:** Payment form appears with:
   - Shipment ID (auto-filled)
   - Suggested Amount (auto-calculated: weight × 5)
4. Fill payment form:
   ```
   Payment Mode: CARD
   Amount: [auto-calculated amount]
   Card Details: (simulated)
   ```
5. Click "Process Payment"

**Expected Result:**
✅ Payment processed successfully
✅ Payment status: COMPLETED
✅ Toast notification with confirmation
✅ Shipment marked for payment update

**Database Verification:**
```sql
SELECT * FROM PAYMENT WHERE shipment_id = <shipment_id> ORDER BY payment_date DESC LIMIT 1;
```

#### Test 6.2: Try Different Payment Modes
**Steps:**
1. Repeat payment process with different modes:
   - **CARD**: Credit/Debit card
   - **CASH**: Cash on delivery
   - **WALLET**: Digital wallet
   - **BANK_TRANSFER**: Bank transfer
   - **CHECK**: Cheque payment

**Expected Result:**
✅ System accepts all payment modes
✅ Payment recorded with selected mode
✅ No errors during processing

---

### Feature 7: Track Shipment

#### Test 7.1: Real-time Tracking
**Steps:**
1. Go to "Shipments" page
2. Click on specific shipment
3. View tracking history section showing:
   - Current location
   - Status updates
   - Timestamp of each update

**Expected Result:**
✅ Tracking updates display chronologically
✅ Latest status at top
✅ Each entry shows: Time, Location, Status, Remarks

**Tracking Status Progression:**
```
2024-04-12 10:00:00 - PENDING - Warehouse A - "Package received at origin"
2024-04-12 12:30:00 - IN_TRANSIT - Route to Chicago - "Handed to delivery agent"
2024-04-12 14:00:00 - IN_TRANSIT - En route - "In transit"
2024-04-12 16:45:00 - DELIVERED - Customer location - "Package delivered"
```

---

## Testing Admin Features

### Feature 1: Admin Login

#### Test 1.1: Login as Admin
**Steps:**
1. Go to Login page
2. Click "ADMIN" toggle button
3. Enter credentials:
   ```
   Email: admin@courier.com
   Password: Admin@12345
   ```
4. Click "Login"

**Expected Result:**
✅ Redirected to Dashboard (Admin version)
✅ Menu shows: Dashboard | Admin Panel
✅ Admin-specific statistics displayed

---

### Feature 2: Admin Dashboard

#### Test 2.1: View Admin Dashboard
**After Logging In as Admin**

**Expected Dashboard Displays:**
```
┌─────────────────────────────────────┐
│ ADMIN DASHBOARD                     │
├─────────────────────────────────────┤
│ SHIPMENT METRICS:                   │
│  • Total Shipments: [count]         │
│  • Delivered: [count]               │
│  • In Transit: [count]              │
│  • Pending: [count]                 │
│  • Cancelled: [count]               │
│                                     │
│ AGENT METRICS:                      │
│  • Total Agents: [count]            │
│  • Available: [count]               │
│  • Busy: [count]                    │
│  • Avg Rating: [rating]             │
│                                     │
│ PAYMENT METRICS:                    │
│  • Completed Payments: [count]      │
│  • Pending Payments: [count]        │
│  • Total Revenue: $[amount]         │
│                                     │
│ VEHICLE METRICS:                    │
│  • Total Vehicles: [count]          │
│  • Active Vehicles: [count]         │
└─────────────────────────────────────┘
```

**Expected Result:**
✅ All metrics display current data
✅ Statistics auto-update when data changes
✅ Refresh button updates all metrics
✅ Data retrieved from `/dashboard/admin/summary` API

---

### Feature 3: Admin Panel - Dispatch Management

#### Test 3.1: Assign Delivery Agent
**Steps:**
1. Click "Admin Panel" menu
2. Click "Assignment" tab
3. Fill assignment form:
   ```
   Select Shipment: [Choose from dropdown]
   Select Agent: [Choose available agent]
   Select Vehicle: [Choose active vehicle]
   Select Route: [Choose route]
   ```
4. Click "Assign Delivery Agent"

**Expected Result:**
✅ Assignment created successfully
✅ Shipment status changes to IN_TRANSIT
✅ Toast: "Delivery assignment created successfully"
✅ Agent becomes BUSY status

**Database Verification:**
```sql
SELECT * FROM DELIVERY_ASSIGNMENT WHERE shipment_id = <shipment_id>;
SELECT availability_status FROM DELIVERY_AGENT WHERE agent_id = <agent_id>;
SELECT * FROM TRACKING WHERE shipment_id = <shipment_id> ORDER BY tracking_timestamp DESC LIMIT 1;
```

**Expected Stored Procedure Call:**
- Calls: `sp_assign_delivery_agent()`
- Validates: Agent exists, Vehicle is ACTIVE, Shipment is PENDING
- Atomically: Creates assignment + Updates status + Creates tracking entry

---

### Feature 4: Admin Panel - Jobs Management

#### Test 4.1: View Background Jobs
**Steps:**
1. Click "Admin Panel" → "Jobs" tab
2. Observe pending background jobs:
   - Payment processing jobs
   - Archival jobs
   - Cleanup jobs

**Expected Result:**
✅ Job list displays
✅ Show job type, status, created time
✅ "Run Now" button appears for each job

#### Test 4.2: Trigger Background Jobs
**Steps:**
1. Click "Run Now" for a job
2. Observe execution

**Expected Result:**
✅ Job executes immediately
✅ Status updates to COMPLETED
✅ Relevant data updates (e.g., pending payments processed)

---

### Feature 5: Admin Panel - Revenue Reports

#### Test 5.1: View Revenue Report
**Steps:**
1. Click "Admin Panel" → "Revenue" tab
2. Observe report displaying:
   - Year selector dropdown
   - Month selector dropdown
3. Adjust filters:
   - Year: 2024, Month: April
4. Click "Generate Report"

**Expected Result:**
✅ Report table displays with columns:
```
┌─────────┬──────────────┬─────────┬────────────┬──────────────┐
│ Month   │ Shipments    │ Revenue │ Avg/Ship   │ Transactions │
├─────────┼──────────────┼─────────┼────────────┼──────────────┤
│ January │ 150          │ $7,500  │ $50        │ 120          │
│ February│ 165          │ $8,250  │ $50        │ 135          │
│ March   │ 172          │ $8,600  │ $50        │ 142          │
│ April   │ 48           │ $2,400  │ $50        │ 40           │
└─────────┴──────────────┴─────────┴────────────┴──────────────┘
```

**Database Verification:**
```sql
-- Check if revenue aggregation query works
SELECT 
    DATE_TRUNC('month', p.payment_date) as month,
    COUNT(DISTINCT s.shipment_id) as shipment_count,
    SUM(p.amount) as total_revenue,
    AVG(p.amount) as avg_amount
FROM PAYMENT p
JOIN SHIPMENT s ON p.shipment_id = s.shipment_id
WHERE p.status = 'COMPLETED'
GROUP BY DATE_TRUNC('month', p.payment_date)
ORDER BY month DESC;
```

---

### Feature 6: Admin Panel - Initial Trigger

#### Test 6.1: Trigger Pending Payments Processing
**Steps:**
1. Create multiple shipments with payments in PENDING status
2. Go to "Admin Panel" → "Jobs" tab
3. Click "Run Now" for "Process Pending Payments"

**Expected Result:**
✅ All PENDING payments processed
✅ Stored procedure `sp_process_pending_payments()` executes
✅ Payment statuses update to COMPLETED
✅ Toast notification shows count of processed payments

**Database Verification:**
```sql
SELECT status, COUNT(*) FROM PAYMENT GROUP BY status;
```

Expected: No PENDING payments remain (all COMPLETED)

---

## Testing Delivery Agent Features

### Feature 1: Delivery Agent Registration

#### Test 1.1: Register as Delivery Agent
**Steps:**
1. Go to Login page
2. Click "Register"
3. Select "DELIVERY_AGENT" from dropdown
4. Fill form:
   ```
   Name: Alex Kumar
   Email: alex.kumar@example.com
   Phone: +12025559876
   Password: JobPass123!
   Agent Role: BIKE_AGENT
   ```
5. Click "Register"

**Expected Result:**
✅ Delivery agent registered successfully
✅ Redirected to login
✅ Agent can now login

**Database Verification:**
```sql
SELECT * FROM DELIVERY_AGENT WHERE user_id = <user_id>;
SELECT * FROM BIKE_AGENT WHERE agent_id = <agent_id>;
-- Check: license_no, max_load populated
```

---

### Feature 2: Delivery Agent Dashboard

#### Test 2.1: View Agent Dashboard
**After Logging In as Delivery Agent**

**Expected Dashboard Displays:**
```
┌─────────────────────────────────────┐
│ DELIVERY AGENT DASHBOARD            │
├─────────────────────────────────────┤
│ My Statistics:                      │
│  • Total Deliveries: [count]        │
│  • Completed Today: [count]         │
│  • Pending Deliveries: [count]      │
│  • Current Rating: [rating]/5.0     │
│                                     │
│ Current Status: [AVAILABLE/BUSY]    │
│ Assigned Vehicle: [vehicle_reg]     │
│ Available Routes: [count]           │
└─────────────────────────────────────┘
```

**Expected Result:**
✅ Agent-specific metrics display
✅ Current availability status shown
✅ Assigned vehicle displayed
✅ Data reflects agent's assignments

---

### Feature 3: View Assigned Deliveries

#### Test 3.1: View My Deliveries
**Steps:**
1. Go to "Shipments" page (Agent version shows "My Deliveries")
2. View all assigned shipments
3. Filter by status if available

**Expected Result:**
✅ Shows only shipments assigned to this agent
✅ Displays all delivery details
✅ Status shown (PENDING, IN_TRANSIT, DELIVERED)

---

### Feature 4: Update Shipment Status

#### Test 4.1: Change Status to IN_TRANSIT
**Steps:**
1. Go to "My Deliveries" page
2. Find a PENDING shipment
3. Observe status dropdown (visible only for agents)
4. Select "IN_TRANSIT"
5. Confirm update

**Expected Result:**
✅ Status changed to IN_TRANSIT
✅ Tracking entry created with current location
✅ Toast: "Status updated to IN_TRANSIT"

**Database Verification:**
```sql
SELECT * FROM TRACKING WHERE shipment_id = <shipment_id> ORDER BY tracking_timestamp DESC LIMIT 1;
-- Latest tracking shows status: IN_TRANSIT
```

#### Test 4.2: Change Status to DELIVERED
**Steps:**
1. Find IN_TRANSIT shipment
2. Select "DELIVERED" status
3. Confirm update

**Expected Result:**
✅ Status changed to DELIVERED
✅ Delivery date auto-set to current date
✅ Agent rating recalculated
✅ Tracking shows delivery location

**Database Verification:**
```sql
SELECT delivery_date, status FROM SHIPMENT WHERE shipment_id = <shipment_id>;
-- delivery_date should be TODAY()
SELECT rating FROM DELIVERY_AGENT WHERE agent_id = <agent_id>;
-- Rating increased if completed on time
```

---

## API Testing with cURL

### Test Group 1: Authentication

#### API 1.1: Register Customer
```bash
curl -X POST http://localhost:8000/auth/register/customer \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Customer",
    "email": "test.customer@example.com",
    "phone": "+12025551111",
    "password": "SecurePass123!",
    "address": "456 Oak Avenue",
    "city": "Los Angeles"
  }'
```

**Expected Response:**
```json
{
  "message": "Customer registered successfully",
  "user_id": 5,
  "email": "test.customer@example.com"
}
```

#### API 1.2: Register Delivery Agent
```bash
curl -X POST http://localhost:8000/auth/register/agent \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Agent",
    "email": "test.agent@example.com",
    "phone": "+12025552222",
    "password": "JobPass123!",
    "agent_role": "TRUCK_AGENT"
  }'
```

**Expected Response:**
```json
{
  "message": "Delivery agent registered successfully",
  "agent_id": 3,
  "email": "test.agent@example.com",
  "agent_role": "TRUCK_AGENT"
}
```

#### API 1.3: Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePass123!"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": 1,
  "role": "CUSTOMER"
}
```

**Save the access_token for next requests:**
```bash
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

### Test Group 2: Shipment Operations

#### API 2.1: Create Shipment
```bash
curl -X POST http://localhost:8000/shipments/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "receiver_name": "Receiver Name",
    "destination_city": "Chicago",
    "weight": 3.5,
    "dimensions": "25x25x20",
    "fragile_flag": true
  }'
```

**Expected Response:**
```json
{
  "shipment_id": 10,
  "customer_id": 1,
  "status": "PENDING",
  "booking_date": "2024-04-12T10:30:00",
  "message": "Shipment created successfully"
}
```

**Save the shipment_id for next tests:**
```bash
SHIPMENT_ID="10"
```

#### API 2.2: Get All Shipments
```bash
curl -X GET http://localhost:8000/shipments/ \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
[
  {
    "shipment_id": 1,
    "receiver_name": "Jane Smith",
    "destination_city": "Los Angeles",
    "status": "PENDING",
    "weight": 2.5,
    "booking_date": "2024-04-11T08:00:00"
  },
  {
    "shipment_id": 2,
    ...
  }
]
```

#### API 2.3: Get Specific Shipment
```bash
curl -X GET http://localhost:8000/shipments/$SHIPMENT_ID \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "shipment_id": 10,
  "customer_id": 1,
  "receiver_name": "Receiver Name",
  "destination_city": "Chicago",
  "weight": 3.5,
  "dimensions": "25x25x20",
  "fragile_flag": true,
  "status": "PENDING",
  "booking_date": "2024-04-12T10:30:00",
  "delivery_date": null
}
```

#### API 2.4: Search Shipments
```bash
curl -X GET "http://localhost:8000/shipments/search?q=Chicago" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "results": [
    {
      "shipment_id": 10,
      "receiver_name": "Receiver Name",
      "destination_city": "Chicago",
      "status": "PENDING"
    }
  ],
  "total": 1
}
```

#### API 2.5: Update Shipment Status
```bash
curl -X PUT http://localhost:8000/shipments/$SHIPMENT_ID/status \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "new_status": "IN_TRANSIT",
    "location": "Chicago Hub",
    "remarks": "Package in transit"
  }'
```

**Expected Response:**
```json
{
  "message": "Shipment status updated successfully",
  "shipment_id": 10,
  "new_status": "IN_TRANSIT"
}
```

---

### Test Group 3: Payment Operations

#### API 3.1: Process Payment
```bash
curl -X POST http://localhost:8000/payments/process \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipment_id": '$SHIPMENT_ID',
    "payer_id": 1,
    "payer_type": "CUSTOMER",
    "amount": 17.50,
    "mode": "CARD"
  }'
```

**Expected Response:**
```json
{
  "message": "Payment processed successfully",
  "payment_id": 5,
  "shipment_id": 10,
  "amount": 17.50,
  "status": "COMPLETED",
  "mode": "CARD"
}
```

#### API 3.2: Search Payments
```bash
curl -X GET "http://localhost:8000/payments/search?status=COMPLETED" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "results": [
    {
      "payment_id": 1,
      "shipment_id": 10,
      "amount": 17.50,
      "status": "COMPLETED",
      "mode": "CARD",
      "payment_date": "2024-04-12T10:35:00"
    }
  ],
  "total": 1
}
```

---

### Test Group 4: Admin Operations

#### API 4.1: Assign Delivery Agent
```bash
# First, login as ADMIN to get admin token
ADMIN_TOKEN="<admin_token_here>"

curl -X POST http://localhost:8000/admin/assign \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipment_id": '$SHIPMENT_ID',
    "agent_id": 1,
    "vehicle_id": 1,
    "route_id": 1
  }'
```

**Expected Response:**
```json
{
  "message": "Assignment created successfully",
  "assignment_id": 3,
  "shipment_id": 10,
  "agent_id": 1,
  "vehicle_id": 1
}
```

#### API 4.2: Get Dashboard Summary (Customer)
```bash
curl -X GET http://localhost:8000/dashboard/summary \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "total_shipments": 5,
  "active_shipments": 2,
  "completed_deliveries": 3,
  "pending_payments": 1,
  "system_logs": [...]
}
```

#### API 4.3: Get Admin Dashboard Summary
```bash
curl -X GET http://localhost:8000/dashboard/admin/summary \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

**Expected Response:**
```json
{
  "shipment_stats": {
    "total": 10,
    "delivered": 5,
    "in_transit": 3,
    "pending": 1,
    "cancelled": 1
  },
  "agent_stats": {
    "total_agents": 3,
    "available": 2,
    "busy": 1,
    "avg_rating": 4.5
  },
  "payment_stats": {
    "completed_payments": 8,
    "pending_payments": 1,
    "total_revenue": 140.00
  },
  "vehicle_stats": {
    "total_vehicles": 4,
    "active_vehicles": 3
  }
}
```

---

### Test Group 5: Error Handling

#### API 5.1: Unauthorized Request (No Token)
```bash
curl -X GET http://localhost:8000/shipments/
```

**Expected Response:**
```json
{
  "detail": "Not authenticated"
}
```
**HTTP Status: 401**

#### API 5.2: Invalid Token
```bash
curl -X GET http://localhost:8000/shipments/ \
  -H "Authorization: Bearer invalid_token_here"
```

**Expected Response:**
```json
{
  "detail": "Invalid authentication credentials"
}
```
**HTTP Status: 401**

#### API 5.3: Forbidden (Insufficient Permissions)
```bash
# Logged in as CUSTOMER trying to access ADMIN endpoint
curl -X POST http://localhost:8000/admin/assign \
  -H "Authorization: Bearer $CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

**Expected Response:**
```json
{
  "detail": "Not authorized"
}
```
**HTTP Status: 403**

#### API 5.4: Not Found
```bash
curl -X GET http://localhost:8000/shipments/99999 \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "detail": "Shipment not found"
}
```
**HTTP Status: 404**

---

## Database Verification

### SQL Queries to Verify Data Integrity

#### 1. User Registration Verification
```sql
-- Check all users in system
SELECT user_id, name, email, role, created_at 
FROM USER_ACCOUNT 
ORDER BY created_at DESC;

-- Check specific customer
SELECT ua.user_id, ua.name, c.address, c.city, c.total_shipments
FROM USER_ACCOUNT ua
JOIN CUSTOMER c ON ua.user_id = c.user_id
WHERE ua.email = 'john.doe@example.com';

-- Check specific agent
SELECT ua.user_id, ua.name, da.availability_status, da.rating, COALESCE(ba.max_load, ta.heavy_capacity) as capacity
FROM USER_ACCOUNT ua
JOIN DELIVERY_AGENT da ON ua.user_id = da.user_id
LEFT JOIN BIKE_AGENT ba ON da.agent_id = ba.agent_id
LEFT JOIN TRUCK_AGENT ta ON da.agent_id = ta.agent_id
WHERE ua.email = 'alex.kumar@example.com';
```

#### 2. Shipment Lifecycle Verification
```sql
-- Complete shipment flow
SELECT 
    s.shipment_id,
    s.customer_id,
    s.status,
    s.booking_date,
    s.delivery_date,
    p.weight,
    p.dimensions,
    p.fragile_flag,
    t.location,
    t.tracking_timestamp
FROM SHIPMENT s
LEFT JOIN PACKAGE p ON s.shipment_id = p.shipment_id
LEFT JOIN TRACKING t ON s.shipment_id = t.shipment_id
WHERE s.shipment_id = 10
ORDER BY t.tracking_timestamp DESC;
```

**Expected Output:**
```
shipment_id | customer_id | status | booking_date | delivery_date | weight | dimensions | fragile | location | tracking_timestamp
10          | 1           | DELIVERED | 2024-04-12... | 2024-04-12... | 3.5    | 25x25x20 | true   | Customer Home | 2024-04-12...
10          | 1           | DELIVERED | 2024-04-12... | 2024-04-12... | 3.5    | 25x25x20 | true   | Final Delivery | 2024-04-12...
10          | 1           | IN_TRANSIT | 2024-04-12... | NULL         | 3.5    | 25x25x20 | true   | Hub A | 2024-04-12...
```

#### 3. Payment Tracking
```sql
-- All payments for specific shipment
SELECT 
    p.payment_id,
    s.shipment_id,
    s.receiver_name,
    p.amount,
    p.mode,
    p.status,
    p.payment_date
FROM PAYMENT p
JOIN SHIPMENT s ON p.shipment_id = s.shipment_id
WHERE s.shipment_id = 10
ORDER BY p.payment_date DESC;
```

#### 4. Delivery Assignment Verification
```sql
-- Check if assignments are properly linked
SELECT 
    da.assignment_id,
    da.shipment_id,
    da.agent_id,
    da.vehicle_id,
    ua.name,
    v.registration_no,
    da.assignment_status
FROM DELIVERY_ASSIGNMENT da
JOIN DELIVERY_AGENT dag ON da.agent_id = dag.agent_id
JOIN USER_ACCOUNT ua ON dag.user_id = ua.user_id
JOIN VEHICLE v ON da.vehicle_id = v.vehicle_id
WHERE da.shipment_id = 10;
```

#### 5. Agent Performance Metrics
```sql
-- Agent delivery statistics
SELECT 
    ua.name,
    da.agent_id,
    da.rating,
    da.availability_status,
    COUNT(DISTINCT s.shipment_id) as total_deliveries,
    COUNT(DISTINCT CASE WHEN s.status = 'DELIVERED' THEN s.shipment_id END) as completed,
    AVG(p.amount) as avg_payment_value
FROM DELIVERY_AGENT da
JOIN USER_ACCOUNT ua ON da.user_id = ua.user_id
LEFT JOIN DELIVERY_ASSIGNMENT das ON da.agent_id = das.agent_id
LEFT JOIN SHIPMENT s ON das.shipment_id = s.shipment_id
LEFT JOIN PAYMENT p ON s.shipment_id = p.shipment_id
GROUP BY da.agent_id, ua.name, da.rating, da.availability_status;
```

#### 6. Revenue Analysis
```sql
-- Monthly revenue breakdown
SELECT 
    DATE_TRUNC('month', p.payment_date)::date as month,
    COUNT(DISTINCT p.payment_id) as total_transactions,
    COUNT(DISTINCT s.shipment_id) as shipment_count,
    SUM(p.amount) as total_revenue,
    AVG(p.amount) as avg_transaction,
    MAX(p.amount) as max_transaction
FROM PAYMENT p
JOIN SHIPMENT s ON p.shipment_id = s.shipment_id
WHERE p.status = 'COMPLETED'
GROUP BY DATE_TRUNC('month', p.payment_date)
ORDER BY month DESC;
```

#### 7. System Health Check
```sql
-- Check for data integrity issues
SELECT 
    'Orphaned Shipments' as check_type,
    COUNT(*) as count
FROM SHIPMENT s
WHERE s.customer_id NOT IN (SELECT user_id FROM CUSTOMER)
UNION ALL
SELECT 
    'Orphaned Packages',
    COUNT(*)
FROM PACKAGE p
WHERE p.shipment_id NOT IN (SELECT shipment_id FROM SHIPMENT)
UNION ALL
SELECT 
    'Orphaned Payments',
    COUNT(*)
FROM PAYMENT p
WHERE p.shipment_id NOT IN (SELECT shipment_id FROM SHIPMENT)
UNION ALL
SELECT 
    'Inactive Vehicles',
    COUNT(*)
FROM VEHICLE
WHERE status != 'ACTIVE'
UNION ALL
SELECT 
    'Agents without assignments',
    COUNT(*)
FROM DELIVERY_AGENT da
WHERE da.agent_id NOT IN (SELECT DISTINCT agent_id FROM DELIVERY_ASSIGNMENT);
```

---

## Comprehensive Test Checklist

### Authentication ✓
- [ ] Customer Registration (email, password hashing, validation)
- [ ] Agent Registration (agent role assignment)
- [ ] Admin Login (pre-created credentials)
- [ ] Login with invalid credentials (error handling)
- [ ] Token validation (JWT verification)
- [ ] Role-based access (CUSTOMER vs ADMIN vs AGENT)

### Customer Features ✓
- [ ] View Dashboard (metrics display)
- [ ] Create Shipment (all fields, validation)
- [ ] Search Shipments (by destination, date, status)
- [ ] View Shipment Details (tracking history)
- [ ] Process Payment (all payment modes)
- [ ] Track Real-time (status updates)
- [ ] Update Profile (if applicable)

### Admin Features ✓
- [ ] Admin Dashboard (all metrics)
- [ ] Assign Delivery Agent (validation, atomicity)
- [ ] View Background Jobs (listing)
- [ ] Trigger Jobs (payment processing)
- [ ] Generate Revenue Reports (filtering, calculations)
- [ ] Manage Vehicles (view, status)
- [ ] Manage Routes (CRUD operations)

### Delivery Agent Features ✓
- [ ] Agent Dashboard (relevant metrics)
- [ ] View Assigned Shipments (filtering)
- [ ] Update Status (PENDING → IN_TRANSIT → DELIVERED)
- [ ] View Tracking History (location updates)
- [ ] Rating System (automatic updates)
- [ ] Availability Status Management

### API Testing ✓
- [ ] Authentication endpoints (register, login)
- [ ] Shipment CRUD operations
- [ ] Payment processing
- [ ] Dashboard endpoints
- [ ] Admin endpoints (authorization)
- [ ] Error handling (401, 403, 404, 500)
- [ ] Response formatting (JSON structure)

### Database Integrity ✓
- [ ] Entity specialization (hierarchy maintained)
- [ ] Referential integrity (no orphaned records)
- [ ] Triggers (automatic updates)
- [ ] Stored procedures (atomicity)
- [ ] Audit trail (all changes logged)
- [ ] Transaction rollback (on errors)

### Security ✓
- [ ] Password hashing (bcrypt)
- [ ] JWT token validation
- [ ] CORS protection
- [ ] SQL injection prevention
- [ ] Role-based access enforcement
- [ ] Sensitive data masking

### Performance ✓
- [ ] Response time < 200ms
- [ ] Query optimization (index usage)
- [ ] Concurrent users (load testing)
- [ ] Error recovery (graceful degradation)
- [ ] Caching (if implemented)

---

## Troubleshooting

### Issue: Backend won't start

**Error:** `Port 8000 already in use`
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual)
taskkill /PID <PID> /F

# Or use different port
uvicorn app.main:app --reload --port 8001
```

### Issue: Database connection failed

**Error:** `could not connect to server: Connection refused`
```bash
# Check PostgreSQL is running
psql -U postgres -c "SELECT version();"

# If not running, start PostgreSQL
# For Windows: Services → PostgreSQL → Start

# Verify connection string in config
cat backend/app/config/database.py
```

### Issue: Frontend can't connect to backend

**Error:** CORS error in browser console
```
Access to XMLHttpRequest at 'http://localhost:8000/...' 
from origin 'http://localhost:5173' has been blocked by CORS policy
```

**Solution:** Backend CORS is configured, ensure backend is running at http://localhost:8000

### Issue: JWT token expired

**Error:** `Invalid authentication credentials`
```
1. Logout from frontend
2. Clear localStorage: localStorage.clear()
3. Login again to get new token
```

### Issue: Payment processing fails

**Error:** `Payment validation failed`
```sql
-- Check if shipment exists
SELECT * FROM SHIPMENT WHERE shipment_id = <id>;

-- Check stored procedure
CALL sp_process_payment(<shipment_id>, <amount>, 'CARD');
```

### Issue: Stored procedure errors

**Error:** `Stored procedure not found`
```bash
# Reload schema
psql -U postgres -d yourdb -f backend/schema.sql
```

### Issue: Frontend shows blank page

**Steps:**
1. Open browser DevTools (F12)
2. Check Console tab for JavaScript errors
3. Check Network tab for failed API calls
4. Verify backend is running
5. Clear browser cache: Ctrl+Shift+Delete

---

## Quick Start Test Script

Run all tests automatically:

```bash
# Backend
cd backend
pip install -r requirements.txt
psql -U postgres -f schema.sql
python seed_admin_data.py
uvicorn app.main:app --reload &

# Frontend (new terminal)
cd frontend
npm install
npm run dev &

# Test API (new terminal)
# Use cURL commands from "API Testing with cURL" section

# Verify Database
psql -U postgres -d yourdb -f TESTING_GUIDE.md
```

---

## Performance Testing

### Load Test Example
```bash
# Using Apache Bench (install with: choco install apache-bench)
ab -n 100 -c 10 http://localhost:8000/shipments/

# n = number of requests
# c = concurrent requests
# Expected: All requests complete in < 10 seconds
```

### Token Response Times
```bash
# Measure login response time
curl -w "@curl-format.txt" -o /dev/null -s \
  -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john.doe@example.com","password":"SecurePass123!"}'

# Expected: < 500ms response time
```

---

**Generated**: April 12, 2026  
**Last Updated**: Complete Testing Documentation  
**Status**: Production-Ready Testing Guide
