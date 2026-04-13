# ⚡ QUICK START - TEST THE FIXED PROJECT

## 🚀 START THE PROJECT (30 seconds)

### Terminal 1: Backend
```bash
cd d:\ADBMS_Project2\backend
python -m uvicorn app.main:app --reload
```
✓ Backend runs on: http://localhost:8000

### Terminal 2: Frontend
```bash
cd d:\ADBMS_Project2\frontend
npm start
```
✓ Frontend runs on: http://localhost:5173

---

## 🧪 QUICK TEST FLOW (2 minutes)

### Test 1: Admin Login & View Agents
```
1. Go to http://localhost:5173
2. Click Login
3. Enter:
   Email: admin@courier.com
   Password: Admin@12345
4. Click the "Agents" button from navbar
5. ✓ See 7 delivery agents with credentials displayed
```

### Test 2: Agent Login
```
1. Logout (or use new tab/incognito)
2. Go to http://localhost:5173  
3. Click Login
4. Enter:
   Email: agent1@courier.com
   Password: Agent123
5. ✓ Should login successfully and show dashboard
```

### Test 3: Assign Agent to Shipment
```
1. Go back to http://localhost:5173
2. Login as admin again (admin@courier.com / Admin@12345)
3. Click "Admin Panel" in navbar
4. Under "DELIVERY ASSIGNMENT":
   - Shipment ID: Select any PENDING shipment
   - Agent ID: Select any AVAILABLE agent
   - Vehicle ID: Select any ACTIVE vehicle
   - Route ID: Select any route
5. Click "ASSIGN" button
6. ✓ See success message: "Agent assigned successfully"
7. ✓ Check that agent status now shows BUSY
```

---

## 📋 TEST CREDENTIALS QUICK REFERENCE

### Admin Access
```
Email:    admin@courier.com
Password: Admin@12345
```

### Test Couriers (All use: Agent123)
```
agent1@courier.com - Alex Johnson (BIKE)
agent2@courier.com - Maria Garcia (TRUCK)
agent3@courier.com - Raj Patel (BIKE)
agent4@courier.com - Sarah Chen (TRUCK)
```

---

## ✅ WHAT SHOULD WORK NOW

- [x] **Courier Login** - Agents can login with Agent123
- [x] **Admin Panel** - Admins see all couriers and credentials
- [x] **View Agents** - Agents page shows all couriers
- [x] **Assign Shipment** - Admin can assign agents to shipments
- [x] **Agent Assignment** - Agents transition to BUSY after assignment
- [x] **Dashboard Stats** - Correct counts displayed
- [x] **Role-Based Access** - Agents can't see admin panel

---

## 🔍 VERIFY AT ANY TIME

Run diagnostic to check system:
```bash
cd d:\ADBMS_Project2\backend
python diagnose.py
```

Should show:
- ✓ 7 Available agents
- ✓ 6+ Pending shipments
- ✓ 4 Active vehicles

---

## 🆘 IF SOMETHING DOESN'T WORK

### "Invalid credentials" on login
```bash
1. Clear browser cache: Ctrl+Shift+Delete
2. Try a different agent: agent2@courier.com / Agent123
3. Check backend is running: python -m uvicorn app.main:app --reload
```

### Agents showing as "NOT AVAILABLE"
```bash
1. Run: python update_passwords.py  (in backend folder)
2. Restart backend
3. Try assignment again
```

### API Error in Admin Panel
```bash
1. Check backend console for error messages
2. Verify all 5 dropdown fields are filled
3. Ensure vehicle is ACTIVE (not MAINTENANCE)
4. Check database: python diagnose.py
```

### "No agents available" error
```bash
1. Go to Agents page - verify agents exist
2. Admin Panel - check number of available agents shown
3. Run: python run_fixes.py (full system reset)
```

---

## 📊 EXPECTED RESULTS

| Test | Expected Result |
|------|-----------------|
| Admin Login | ✓ Dashboard shows |
| View Agents | ✓ 7 agents listed with creds |
| Agent Login | ✓ Dashboard shows |
| Assignment | ✓ Success message appears |
| After Assignment | ✓ Agent status = BUSY |
| New Assignment | ✓ Another agent available |

---

## 🎬 DEMO SCRIPT (For Presentation)

1. **Open project** - Show folder structure
2. **Start backend** - `python -m uvicorn app.main:app --reload`
3. **Start frontend** - `npm start`
4. **Login as Admin** - Show admin dashboard
5. **Browse Agents** - Highlight courier credentials display
6. **Do Assignment** - Assign agent1 to shipment
7. **Show Success** - "Agent assigned successfully"
8. **Login as Agent** - Switch to agent1@courier.com
9. **Show Agent View** - Agent sees related info

---

## 📞 IF HELP NEEDED

Check files in order:
1. `d:\ADBMS_Project2\FIXED_BUGS_LOG.md` - What was fixed
2. `d:\ADBMS_Project2\BUG_FIXES_COMPLETE.md` - Detailed guide
3. Backend console - Error messages
4. Browser console (F12) - Frontend errors
5. `python diagnose.py` - System health

---

**All bugs are fixed! Project is ready to demo!** 🎉
