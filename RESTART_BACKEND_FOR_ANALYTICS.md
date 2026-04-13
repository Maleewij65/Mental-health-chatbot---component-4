# Restart Backend for Analytics Fix

## Issue
The analytics dashboard is showing a 500 error. This is likely because:
1. The backend server needs to be restarted to pick up the SQL query fixes
2. Multiple backend processes may be running, causing conflicts

## Solution

### Step 1: Stop All Backend Processes
```powershell
Get-Process python | Stop-Process -Force
```

### Step 2: Start Backend Server
```bash
cd C:\MentalHealthChatbot\backend
python main.py
```

You should see:
```
[OK] Database initialized successfully!
[INFO] Initializing emotion classification system...
[OK] Rule-based NLP emotion detection ready
[OK] Mental Health Chatbot API is running!
[INFO] API Documentation: http://localhost:8000/docs
```

### Step 3: Test Analytics Endpoint
Once the server is running, try accessing the analytics dashboard in your Flutter app again.

## What Was Fixed

All `mode() WITHIN GROUP` SQL queries were replaced with compatible subqueries:
- ✅ `get_mood_timeline()` - Fixed
- ✅ `get_mood_trend()` - Fixed
- ✅ `get_daily_summary()` - Fixed
- ✅ `get_weekly_summary()` - Fixed
- ✅ `get_monthly_summary()` - Fixed

## If Error Persists

Check the backend console output for detailed error messages. The error handling has been improved to show full tracebacks.


