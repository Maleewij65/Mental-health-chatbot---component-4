# Smart Intervention System for Mental Health

A Flutter mobile application with a FastAPI backend that provides mental health support using Cognitive Behavioral Therapy (CBT) techniques.

## Features

- **CBT-based Chatbot**: Evidence-based responses using Cognitive Behavioral Therapy techniques
- **Emotion Detection**: Automatically detects user emotions (anxiety, depression, stress, loneliness)
- **Mood Tracking**: Tracks mood scores over time with visual analytics
- **Conversation History**: Saves and retrieves conversation history
- **Crisis Detection**: Identifies crisis situations and provides appropriate resources
- **Statistics Dashboard**: View progress, mood trends, and insights

## Project Structure

```
MentalHealthChatbot/
├── backend/              # FastAPI backend
│   ├── main.py          # API endpoints
│   ├── models.py        # Pydantic models
│   ├── database.py      # Database operations
│   ├── cbt_responses.py # CBT response logic
│   └── requirements.txt # Python dependencies
└── mental_health_chat/   # Flutter mobile app
    └── lib/
        ├── main.dart           # App entry point
        ├── screens/            # UI screens
        ├── providers/          # State management
        ├── services/           # API service
        ├── models/             # Data models
        └── widgets/            # Reusable widgets
```

## Setup Instructions

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database:**
   - Install PostgreSQL
   - Create a database named `mental_health_chatbot`
   - Create a `.env` file in the `backend` directory:
     ```
     DATABASE_HOST=localhost
     DATABASE_PORT=5432
     DATABASE_NAME=mental_health_chatbot
     DATABASE_USER=postgres
     DATABASE_PASSWORD=your_password_here
     ```

5. **Run the backend server:**
   ```bash
   python main.py
   ```
   The API will be available at `http://localhost:8000`
   API documentation: `http://localhost:8000/docs`

### Flutter App Setup

1. **Navigate to Flutter app directory:**
   ```bash
   cd mental_health_chat
   ```

2. **Install dependencies:**
   ```bash
   flutter pub get
   ```

3. **Configure API URL:**
   - For Android emulator: Already configured to use `10.0.2.2:8000`
   - For iOS simulator: Change `baseUrl` in `lib/services/api_service.dart` to `http://localhost:8000`
   - For physical device: Change `baseUrl` to your computer's IP address (e.g., `http://192.168.1.100:8000`)

4. **Run the app:**
   ```bash
   flutter run
   ```

## API Endpoints

Extended Stats and Reports

- `GET /stats/extended/{user_id}?days=30&period=daily` - Returns an extended JSON with dominant emotion, risk level, emotion distribution, emotional stability, sentiment ratio, sudden change detection, improvement status, etc.
- `GET /report/{user_id}?days=30` - Returns a downloadable JSON report summarizing the user's mental health metrics for the requested period.


- `POST /chat` - Send a message and get CBT-based response
- `GET /history/{user_id}` - Get conversation history
- `GET /mood-trend/{user_id}` - Get mood trend data
- `GET /stats/{user_id}` - Get user statistics
- `GET /stats/extended/{user_id}` - Get extended statistics (dominant emotion, risk level, distribution, stability, recommendations)
- `GET /report/{user_id}` - Download a JSON mental health summary report
- `GET /health` - Health check endpoint

## Technologies Used

### Backend
- FastAPI - Modern Python web framework
- PostgreSQL - Relational database
- Pydantic - Data validation
- Uvicorn - ASGI server

### Frontend
- Flutter - Cross-platform mobile framework
- Provider - State management
- fl_chart - Chart visualization
- http - HTTP client
- shared_preferences - Local storage









