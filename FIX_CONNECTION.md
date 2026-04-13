# Fix Network Connection Issue

## Problem
The Flutter app cannot connect to the backend at `http://10.0.2.2:8000`

## Quick Fix Steps

### Step 1: Verify Backend is Running
1. Open a new terminal/PowerShell
2. Navigate to backend folder:
   ```bash
   cd C:\MentalHealthChatbot\backend
   ```
3. Start the server:
   ```bash
   python main.py
   ```
4. You should see: `[OK] Mental Health Chatbot API is running!`
5. **Keep this terminal open** - don't close it!

### Step 2: Allow Python Through Windows Firewall

**Option A: Using PowerShell (Run as Administrator)**
```powershell
New-NetFirewallRule -DisplayName "Python Backend Port 8000" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

**Option B: Using Windows GUI**
1. Press `Win + R`, type `wf.msc`, press Enter
2. Click "Inbound Rules" → "New Rule..."
3. Select "Port" → Next
4. Select "TCP" and enter port `8000` → Next
5. Select "Allow the connection" → Next
6. Check all profiles (Domain, Private, Public) → Next
7. Name it "Python Backend 8000" → Finish

### Step 3: Verify You're Using Android Emulator

The app is configured for **Android Emulator only**:
- ✅ Android Emulator: Uses `10.0.2.2:8000` (already configured)
- ❌ Physical Device: Needs your computer's IP address
- ❌ iOS Simulator: Needs `localhost:8000`

**To check if you're using an emulator:**
- Look at your Flutter run output - it should say "Android Emulator"
- Or check Android Studio's AVD Manager

### Step 4: Get Your Computer's IP (For Physical Device)

If you're using a **physical Android device**:

1. Find your IP address:
   ```powershell
   ipconfig
   ```
   Look for "IPv4 Address" under your active network adapter (usually WiFi or Ethernet)
   Example: `192.168.1.100`

2. Update `mental_health_chat/lib/services/api_service.dart`:
   ```dart
   static const String baseUrl = 'http://192.168.1.100:8000'; // Your IP here
   ```

3. Make sure your phone and computer are on the **same WiFi network**

### Step 5: Test the Connection

1. **Test backend from computer:**
   ```bash
   cd backend
   python test_connection.py
   ```
   Should show: `[OK] All tests passed!`

2. **Test from browser:**
   - Open: `http://localhost:8000/docs`
   - You should see the API documentation

3. **Rebuild Flutter app:**
   ```bash
   cd mental_health_chat
   flutter clean
   flutter pub get
   flutter run
   ```

## Still Not Working?

### Check 1: Is the backend actually running?
- Look for the terminal with `[OK] Mental Health Chatbot API is running!`
- If not, start it: `cd backend && python main.py`

### Check 2: Can you access from browser?
- Open: `http://localhost:8000/health`
- Should show JSON response
- If not, backend isn't running properly

### Check 3: Are you using the right device?
- **Android Emulator**: Should work with `10.0.2.2:8000`
- **Physical Device**: Need to change to your computer's IP
- **iOS Simulator**: Need to change to `localhost:8000`

### Check 4: Firewall blocking?
- Try temporarily disabling Windows Firewall to test
- If it works, re-enable and add the firewall rule properly

### Check 5: Multiple backend instances?
- Check: `netstat -ano | findstr :8000`
- If multiple processes, kill them and restart:
  ```powershell
  # Find process IDs
  netstat -ano | findstr :8000
  # Kill them (replace PID with actual process ID)
  taskkill /PID <PID> /F
  ```

## Alternative: Use a Different Port

If port 8000 is blocked, try port 8080:

1. **Update backend/main.py:**
   ```python
   uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
   ```

2. **Update mental_health_chat/lib/services/api_service.dart:**
   ```dart
   static const String baseUrl = 'http://10.0.2.2:8080';
   ```

3. Restart both backend and Flutter app

## Need More Help?

1. Check backend logs for errors
2. Check Flutter logs: `flutter run -v`
3. Verify network security config is in place
4. Make sure AndroidManifest.xml has Internet permission









