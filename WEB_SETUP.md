# Running Flutter App in Web Browser

## Quick Fix for Web

When running Flutter app in a **web browser**, the API service now automatically uses `localhost:8000` instead of `10.0.2.2:8000`.

## Steps to Run

### 1. Start the Backend Server

Open a terminal and run:
```bash
cd C:\MentalHealthChatbot\backend
python main.py
```

You should see:
```
[OK] Mental Health Chatbot API is running!
[INFO] API Documentation: http://localhost:8000/docs
```

**Keep this terminal open!**

### 2. Run Flutter Web

In another terminal:
```bash
cd C:\MentalHealthChatbot\mental_health_chat
flutter run -d chrome
```

Or select web when prompted:
```bash
flutter run
# Then select 'Chrome' from the device list
```

### 3. Test the Connection

1. The app should open in your browser
2. Try sending a message
3. It should connect to `http://localhost:8000`

## Platform-Specific URLs

The API service now automatically detects the platform:

- **Web Browser**: `http://localhost:8000` ✅ (automatic)
- **Android Emulator**: `http://10.0.2.2:8000` ✅ (automatic)
- **iOS Simulator**: `http://localhost:8000` (change in api_service.dart)
- **Physical Device**: Your computer's IP (e.g., `http://192.168.8.100:8000`)

## Troubleshooting

### CORS Errors in Browser

If you see CORS errors, the backend already has CORS configured to allow all origins. If issues persist:

1. Check browser console (F12) for specific errors
2. Verify backend is running: `http://localhost:8000/docs`
3. Make sure you're using the latest code with platform detection

### Backend Not Accessible

1. **Check if backend is running:**
   ```bash
   cd backend
   python test_connection.py
   ```

2. **Test in browser:**
   - Open: `http://localhost:8000/health`
   - Should show JSON response

3. **Check firewall:**
   - Windows Firewall might block connections
   - See `FIX_CONNECTION.md` for firewall setup

## Notes

- The app automatically detects if it's running on web
- No need to manually change URLs anymore
- For physical devices, you still need to update the IP in `api_service.dart`





