# Courier Management System - API Testing Guide

This guide contains examples for testing the backend.

## 1. Authentication & Registration

### Register a new Customer
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/auth/register/customer' \
  -H 'Content-Type: application/json' \
  -d '{
  "name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "password": "securepassword123",
  "address": "123 Main St",
  "city": "New York"
}'
```

### Login Customer
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/auth/login' \
  -H 'Content-Type: application/json' \
  -d '{
  "email": "john.doe@example.com",
  "password": "securepassword123"
}'
```

## 2. Shipments

### Create a Shipment
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/shipments/' \
  -H 'Content-Type: application/json' \
  -d '{
  "customer_id": 1,
  "receiver_name": "Jane Smith",
  "destination_city": "Los Angeles",
  "weight": 2.5,
  "dimensions": "10x10x10",
  "fragile_flag": true
}'
```

### Search Shipments
```bash
curl -X 'GET' \
  'http://127.0.0.1:8000/shipments/search?q=Los Angeles' \
  -H 'accept: application/json'
```

### Update Shipment Status
```bash
curl -X 'PUT' \
  'http://127.0.0.1:8000/shipments/1/status' \
  -H 'Content-Type: application/json' \
  -d '{
  "new_status": "IN_TRANSIT",
  "location": "Warehouse A",
  "remarks": "Package has been received at origin hub"
}'
```

## 3. Payments

### Process a Payment
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/payments/process' \
  -H 'Content-Type: application/json' \
  -d '{
  "shipment_id": 1,
  "payer_id": 1,
  "payer_type": "CUSTOMER",
  "amount": 49.99,
  "mode": "CARD"
}'
```

## 4. Dashboard

### Get Dashboard Statistics
```bash
curl -X 'GET' \
  'http://127.0.0.1:8000/dashboard/summary' \
  -H 'accept: application/json'
```

---
**Note:** Ensure you prefix `http://127.0.0.1:8000` assuming the app is run locally with:
`uvicorn app.main:app --reload`
