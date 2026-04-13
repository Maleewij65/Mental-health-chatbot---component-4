# Quick Fix for Connection Error

## The Problem
Your Flutter app shows: "Unable to connect to server. Make sure the backend is running at http://10.0.2.2:8000"

## Solution (3 Steps)

### ✅ Step 1: Start the Backend Server

Open a **new terminal/PowerShell window** and run:

```bash
cd C:\MentalHealthChatbot\backend
python main.py
```

**IMPORTANT:** Keep this terminal open! You should see:
```
[OK] Mental Health Chatbot API is running!
[INFO] API Documentation: http://localhost:8000/docs
```

### ✅ Step 2: Fix Windows Firewall

**Option A: Run the script (Easiest)**
1. Right-click on `backend/fix_firewall.ps1`
2. Select "Run with PowerShell" (as Administrator)
3. Follow the prompts

**Option B: Manual (If script doesn't work)**
1. Press `Win + R`, type `wf.msc`, press Enter
2. Click "Inbound Rules" → "New Rule..."
3. Select "Port" → Next
4. Select "TCP" → Enter port `8000` → Next
5. Select "Allow the connection" → Next
6. Check all (Domain, Private, Public) → Next
7. Name: "Python Backend 8000" → Finish

### ✅ Step 3: Rebuild Flutter App

```bash
cd C:\MentalHealthChatbot\mental_health_chat
flutter clean
flutter run
```

## Verify It's Working

1. **Backend is running?** Check the terminal - should show `[OK] Mental Health Chatbot API is running!`
2. **Can access in browser?** Open: `http://localhost:8000/docs` - should show API docs
3. **App connects?** Try sending a message in the app

## Still Not Working?

### Check: Are you using Android Emulator?
- ✅ **Android Emulator**: Should work with `10.0.2.2:8000` (already configured)
- ❌ **Physical Device**: Need to change IP in `api_service.dart` to your computer's IP
- ❌ **iOS Simulator**: Need to change to `localhost:8000`

### Check: Is backend actually running?
Run this to test:
```bash
cd backend
python test_connection.py
```
Should show: `[OK] All tests passed!`

### Check: Multiple backend instances?
```powershell
netstat -ano | findstr :8000
```
If you see multiple processes, kill them:
```powershell
taskkill /PID <PID> /F
```
Then restart: `python main.py`

## For Physical Android Device

If you're using a **real phone** (not emulator):

1. Find your computer's IP:
   ```powershell
   ipconfig
   ```
   Look for "IPv4 Address" (e.g., `192.168.8.100`)

2. Update `mental_health_chat/lib/services/api_service.dart`:
   ```dart
   static const String baseUrl = 'http://192.168.8.100:8000'; // Your IP
   ```

3. Make sure phone and computer are on **same WiFi**

## Need More Help?

See `FIX_CONNECTION.md` for detailed troubleshooting.






