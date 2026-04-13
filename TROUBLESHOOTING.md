# Troubleshooting Network Connection Issues

## Common Issues and Solutions

### Issue: "Failed to fetch" or "Network error" when sending messages

#### Solution 1: Verify Backend is Running
1. Check if the backend server is running:
   ```bash
   cd backend
   python main.py
   ```
   You should see: `[OK] Mental Health Chatbot API is running!`

2. Test the API in your browser:
   - Open: `http://localhost:8000/docs`
   - You should see the FastAPI documentation

#### Solution 2: Check Android Emulator Configuration

**For Android Emulator:**
- The app uses `http://10.0.2.2:8000` (Android emulator's way to access localhost)
- Make sure you're using an Android emulator, not a physical device

**For Physical Android Device:**
1. Find your computer's IP address:
   - Windows: Open PowerShell and run: `ipconfig`
   - Look for "IPv4 Address" (e.g., `192.168.1.100`)
   
2. Update `mental_health_chat/lib/services/api_service.dart`:
   ```dart
   static const String baseUrl = 'http://YOUR_IP_ADDRESS:8000';
   // Example: static const String baseUrl = 'http://192.168.1.100:8000';
   ```

3. Make sure your phone and computer are on the same WiFi network

**For iOS Simulator:**
1. Update `mental_health_chat/lib/services/api_service.dart`:
   ```dart
   static const String baseUrl = 'http://localhost:8000';
   ```

#### Solution 3: Check Firewall Settings
- Windows Firewall might be blocking port 8000
- Allow Python through Windows Firewall:
  1. Open Windows Defender Firewall
  2. Click "Allow an app or feature"
  3. Find Python and check both "Private" and "Public"

#### Solution 4: Verify Android Permissions
The AndroidManifest.xml should have:
- Internet permission
- Network security config for HTTP connections

These have been added automatically.

#### Solution 5: Restart Everything
1. Stop the backend server (Ctrl+C)
2. Restart the backend: `python main.py`
3. Stop the Flutter app
4. Rebuild and run: `flutter run`

## Testing the Connection

### Test Backend Directly:
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test123", "message": "hello"}'
```

### Check if Port 8000 is Listening:
```powershell
netstat -ano | findstr :8000
```

## Still Having Issues?

1. **Check backend logs** - Look for error messages when you send a message
2. **Check Flutter logs** - Run `flutter run` in verbose mode: `flutter run -v`
3. **Try a different port** - Change backend port to 8080 and update the app accordingly
4. **Verify database connection** - Run `python setup_database.py` to test database

## Quick Checklist

- [ ] Backend server is running (`python main.py`)
- [ ] Backend accessible at `http://localhost:8000/docs`
- [ ] Database is set up and connected
- [ ] Android emulator is running (for Android)
- [ ] Correct baseUrl in `api_service.dart` for your platform
- [ ] Internet permission in AndroidManifest.xml
- [ ] Network security config file exists
- [ ] Firewall allows Python/port 8000









