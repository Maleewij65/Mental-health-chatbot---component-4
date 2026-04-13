# How to Start the Backend Server

## Quick Start

The error you're seeing means the backend server is not running. Here's how to fix it:

### Step 1: Start the Backend Server

Open a **new terminal/PowerShell window** and run:

```bash
cd C:\MentalHealthChatbot\backend
python main.py
```

**IMPORTANT:** Keep this terminal window open! You should see:
```
[OK] Mental Health Chatbot API is running!
[INFO] API Documentation: http://localhost:8000/docs
```

### Step 2: Verify It's Running

Open your browser and go to:
- `http://localhost:8000/docs` - Should show API documentation
- `http://localhost:8000/health` - Should show `{"status":"healthy"}`

### Step 3: Test Your Flutter App

Once the backend is running, go back to your Flutter app and try sending a message again.

## Alternative: Use the Batch File

You can also use the provided batch file:

```bash
cd C:\MentalHealthChatbot\backend
start_server.bat
```

## Troubleshooting

### If you get "Module not found" errors:
```bash
cd backend
pip install -r requirements.txt
```

### If you get database connection errors:
1. Make sure PostgreSQL is running
2. Check your `.env` file in the backend directory
3. Run: `python setup_database.py`

### If port 8000 is already in use:
1. Find what's using it: `netstat -ano | findstr :8000`
2. Kill the process or change the port in `main.py`

## Remember

**The backend must be running for the Flutter app to work!**

Keep the backend terminal open while using the app.


