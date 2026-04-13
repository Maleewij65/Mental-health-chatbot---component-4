import os
# Run transformers / HF hub in offline mode during local development to avoid
# long network calls and blocking model downloads.
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ['HF_DATASETS_OFFLINE'] = '1'

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from contextlib import asynccontextmanager
from models import ChatRequest, ChatResponse, ConversationHistory, UserStats, MoodTrack
from database import (
    init_database, save_conversation, get_session_state, 
    update_session_state, get_conversation_history,
    get_mood_trend, get_user_stats,
    fetch_conversations_for_period, count_crisis_messages, last_conversation_timestamp
)
from cbt_responses import get_cbt_response
from nlp_processor import NLPEmotionDetector
from enhanced_responses import EnhancedResponseGenerator
from bert_emotion_classifier import DistilBERTEmotionClassifier
from auth_routes import router as auth_router
from digital_twin_routes import router as digital_twin_router
from ai_responses import AIResponseGenerator


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_database()
    print("[OK] Mental Health Chatbot API is running!")
    print("[INFO] API Documentation: http://localhost:8000/docs")
    yield
    # Shutdown (if needed)
    pass


app = FastAPI(
    title="Mental Health Chatbot API",
    description="CBT-based mental health support chatbot with DistilBERT emotion detection",
    version="2.0.0",
    lifespan=lifespan
)

# Authentication routes
app.include_router(auth_router)

# Digital Twin routes
app.include_router(digital_twin_router)

# Initialize emotion classification components (global)
bert_classifier = None
use_bert = False
nlp_detector = None
response_generator = None
ai_generator = None

def initialize_emotion_classifiers():
    """Initialize emotion classification system"""
    global bert_classifier, use_bert, nlp_detector, response_generator, ai_generator
    
    print("[INFO] Initializing emotion classification system...")
    try:
        bert_classifier = DistilBERTEmotionClassifier()
        use_bert = bert_classifier.model is not None
        if use_bert:
            print("[OK] DistilBERT emotion classifier ready")
        else:
            print("[INFO] Using fallback NLP emotion detection")
    except Exception as e:
        print(f"[WARNING] Failed to initialize DistilBERT: {e}")
        print("[INFO] Using fallback NLP emotion detection")
        bert_classifier = None
        use_bert = False
    
    # Initialize fallback NLP components
    nlp_detector = NLPEmotionDetector()
    response_generator = EnhancedResponseGenerator()
    ai_generator = AIResponseGenerator()

# Initialize on startup
initialize_emotion_classifiers()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def detect_intent(message: str):
    """Detect user's emotional intent using DistilBERT (with fallback)"""
    if use_bert and bert_classifier:
        # Use DistilBERT for emotion classification
        intent, confidence = bert_classifier.get_primary_emotion(message)
        return intent, confidence
    else:
        # Fallback to rule-based NLP detector
        intent, confidence = nlp_detector.get_primary_emotion(message)
        return intent, confidence


def has_emotional_keywords(message: str, intent: str) -> bool:
    """Check if message actually contains emotional keywords for the detected intent"""
    message_lower = message.lower()
    
    # Get the emotion patterns from NLP detector
    emotion_patterns = nlp_detector.emotion_patterns
    
    if intent in emotion_patterns:
        keywords = emotion_patterns[intent].get("keywords", [])
        # Check if any keyword from this emotion is actually in the message
        for keyword in keywords:
            if keyword in message_lower:
                return True
    
    return False


def contains_any_emotional_keywords(message: str) -> bool:
    """Check if message contains emotional keywords from ANY emotional category"""
    message_lower = message.lower()
    emotion_patterns = nlp_detector.emotion_patterns
    
    emotional_intents = ["express_anxiety", "express_depression", "express_stress", "express_loneliness", "crisis", "feeling_better"]
    
    for emotion in emotional_intents:
        if emotion in emotion_patterns:
            keywords = emotion_patterns[emotion].get("keywords", [])
            for keyword in keywords:
                if keyword in message_lower:
                    print(f"[DEBUG] Found emotional keyword: '{keyword}' for emotion: {emotion}")
                    return True
    
    return False

def get_mood_score(intent, sentiment: float = 0.0):
    """Map intent to mood score (0-10) with sentiment adjustment"""
    base_mood_mapping = {
        "express_anxiety": 3,
        "express_depression": 2,
        "express_stress": 3,
        "express_loneliness": 3,
        "feeling_better": 7,
        "greet": 5,
        "general": 5,
        "crisis": 1
    }
    
    base_score = base_mood_mapping.get(intent, 5)
    
    # Adjust based on sentiment (-1 to 1, mapped to -2 to +2 mood adjustment)
    sentiment_adjustment = sentiment * 2
    
    # Calculate final score (clamped to 0-10)
    final_score = int(max(0, min(10, base_score + sentiment_adjustment)))
    
    return final_score

from auth import get_current_user


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    """Main chat endpoint - handles user messages with enhanced NLP"""
    try:
        user_id = current_user['id']
        print(f"DEBUG: Chat endpoint called for user: {user_id}") # Added debug

        # Get session state for context
        session = get_session_state(user_id)
        previous_intent = session.get('previous_intent', None)

        # Detect intent using DistilBERT (or fallback)
        intent, confidence = detect_intent(request.message)

        # Get emotion intensity
        if use_bert and bert_classifier:
            intensity = bert_classifier.get_emotion_intensity(request.message, intent)
        else:
            intensity = nlp_detector.get_emotion_intensity(request.message, intent)

        # Debug logs
        print(f"INTENT: {intent}")

        # Check if message is a tip/advice request
        is_tip_request = nlp_detector.is_tip_request(request.message)
        print(f"[DEBUG] Is tip request: {is_tip_request}")

        # Check if message contains emotional keywords from ANY emotional category
        has_emotions = contains_any_emotional_keywords(request.message)
        print(f"[DEBUG] Has emotional keywords: {has_emotions}")

        # Routing decision tree
        if is_tip_request or has_emotions:
            # Tip requests or explicit emotional keyword content → USE CBT (includes tip generation)
            print("ROUTE: CBT")
            # Generate enhanced, context-aware CBT response
            bot_response, cbt_technique = response_generator.generate_response(
                intent=intent,
                message=request.message,
                intensity=intensity,
                previous_intent=previous_intent
            )
            # Get mood score (enhanced with sentiment)
            sentiment = nlp_detector.calculate_sentiment_score(request.message)
            mood_score = get_mood_score(intent, sentiment)
            label = None
            
        else:  # No emotional keywords and not a tip request → USE AI
            print("ROUTE: AI")
            # Generate AI casual response
            bot_response = ai_generator.generate_casual_response(request.message)
            if bot_response is None:
                # Fallback if AI fails
                bot_response = "I'm here to chat! What's on your mind?"
            cbt_technique = "AI Casual"
            # Calculate real mood score for database (don't affect analytics)
            sentiment = nlp_detector.calculate_sentiment_score(request.message)
            real_mood_score = get_mood_score(intent, sentiment)
            # Override for response only
            mood_score = 5  # Fixed for casual mode
            label = "Casual talk"

        # Save conversation with real mood score (for analytics)
        save_mood_score = real_mood_score if 'real_mood_score' in locals() else mood_score
            
        save_conversation(
            user_id,
            request.message,
            bot_response,
            intent,
            confidence,
            cbt_technique,
            save_mood_score
        )

        # Update session state
        update_session_state(user_id, intent, save_mood_score)

        # Create response
        response = ChatResponse(
            response=bot_response,
            intent=intent,
            confidence=confidence,
            timestamp=datetime.now().isoformat(),
            cbt_technique=cbt_technique,
            mood_score=mood_score,
            label=label
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        error_type = type(e).__name__
        error_repr = repr(e)
        print(f"Error in chat endpoint: {error_type} - {error_repr}")
        import traceback
        traceback.print_exc()
        detail = f"An unhandled exception occurred: {error_type}"
        if hasattr(e, 'message') and e.message:
            detail += f" - {e.message}"
        elif error_repr:
            detail = error_repr
        raise HTTPException(status_code=500, detail=detail)

@app.get("/history/{user_id}")
async def get_history(user_id: str, limit: int = 20, current_user: dict = Depends(get_current_user)): # Added current_user dependency
    """Get conversation history for a user"""
    print(f"DEBUG (Backend): History endpoint called for user_id: {user_id}, limit: {limit}") # Added debug
    print(f"DEBUG (Backend): Current authenticated user for history: {current_user['id']}") # Added debug
    from auth import status # Import status for HTTP_403_FORBIDDEN
    
    # Check if the requested user_id matches the authenticated user's ID
    if user_id != current_user['id']:
        print(f"DEBUG (Backend): Unauthorized attempt to access history for user_id: {user_id} by user: {current_user['id']}") # Added debug
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's history"
        )

    try:
        history = get_conversation_history(user_id, limit)
        print(f"DEBUG (Backend): Successfully fetched {len(history)} history items for user_id: {user_id}") # Added debug
        return {
            "user_id": user_id,
            "total": len(history),
            "conversations": history
        }
    except Exception as e:
        print(f"DEBUG (Backend): Error fetching history for user_id {user_id}: {e}") # Added debug
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/mood-trend/{user_id}")
async def mood_trend(user_id: str, days: int = 7, current_user: dict = Depends(get_current_user)):
    """Get mood trend for last N days"""
    # Check if the requested user_id matches the authenticated user's ID
    if user_id != current_user['id']:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to access this user's mood trend"
        )

    try:
        trend = get_mood_trend(user_id, days)
        return {
            "user_id": user_id,
            "days": days,
            "trend": trend
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats/{user_id}", response_model=UserStats)
async def user_statistics(user_id: str, current_user: dict = Depends(get_current_user)):
    """Get user statistics"""
    # Check if the requested user_id matches the authenticated user's ID
    if user_id != current_user['id']:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to access this user's statistics"
        )

    try:
        stats = get_user_stats(user_id)
        trend = get_mood_trend(user_id, 7)

        return UserStats(
            total_conversations=stats['total_conversations'],
            average_mood=stats['average_mood'],
            mood_trend=trend,
            most_common_emotion=stats['most_common_emotion']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats/extended/{user_id}")
async def user_statistics_extended(user_id: str, days: int = 30, period: str = "daily", current_user: dict = Depends(get_current_user)):
    """Extended stats endpoint - computes many aggregated metrics for UX"""
    # Check if the requested user_id matches the authenticated user's ID
    if user_id != current_user['id']:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to access this user's extended statistics"
        )

    print(f"[INFO] Extended stats request for user={user_id}, days={days}, period={period}")
    try:
        # Fetch raw conversations in period
        convs = fetch_conversations_for_period(user_id, days)
        if not convs:
            # Return defaults
            return {
                'dominant_emotion': 'none',
                'risk_level': 'low',
                'emotion_distribution': {},
                'emotion_history': [],
                'mood_trend': get_mood_trend(user_id, 7),
                'sentiment_ratio': {'positive': 0, 'negative': 0},
                'emotional_stability': 0.0,
                'most_frequent_emotion': 'none',
                'sudden_change_detected': False,
                'improvement_status': 'stable',
                'analyzed_messages': 0,
                'last_analysis_timestamp': None,
                'personalized_recommendation': 'Keep engaging with the chatbot for more insights.',
                'risk_alert': False
            }

        # Emotion counts
        intent_counts = {}
        moods = []
        sentiments = {'positive': 0, 'negative': 0, 'neutral': 0}
        from statistics import mean, stdev
        for c in convs:
            intent = c.get('intent') or 'general'
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
            if c.get('mood_score') is not None:
                moods.append(c['mood_score'])
            # Calculate sentiment
            try:
                s = nlp_detector.calculate_sentiment_score(c.get('user_message',''))
                if s > 0.2:
                    sentiments['positive'] += 1
                elif s < -0.2:
                    sentiments['negative'] += 1
                else:
                    sentiments['neutral'] += 1
            except Exception:
                sentiments['neutral'] += 1

        total = len(convs)
        # Map to user-friendly categories
        mapping = {
            'feeling_better': 'happy',
            'express_depression': 'sad',
            'express_anxiety': 'anxious',
            'express_stress': 'stressed',
            'general': 'neutral',
            'greet': 'neutral',
            'express_loneliness': 'lonely',
            'crisis': 'crisis'
        }
        distribution = {}
        for intent, cnt in intent_counts.items():
            label = mapping.get(intent, 'other')
            distribution[label] = distribution.get(label, 0) + cnt

        # Dominant emotion
        dominant = max(intent_counts.items(), key=lambda x: x[1])[0]

        # Most frequent in mapped labels
        most_freq_label = max(distribution.items(), key=lambda x: x[1])[0]

        # Mood statistics
        avg_mood = mean(moods) if moods else None
        stability = stdev(moods) if len(moods) > 1 else 0.0

        # Sudden change detection: compare last 3 days avg to previous 3 days
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        last_window_start = now - timedelta(days=3)
        prev_window_start = now - timedelta(days=6)
        last_vals = [c['mood_score'] for c in convs if c.get('mood_score') is not None and c['created_at'] and datetime.fromisoformat(str(c['created_at'])) >= last_window_start]
        prev_vals = [c['mood_score'] for c in convs if c.get('mood_score') is not None and c['created_at'] and datetime.fromisoformat(str(c['created_at'])) >= prev_window_start and datetime.fromisoformat(str(c['created_at'])) < last_window_start]
        sudden = False
        if last_vals and prev_vals:
            if abs(mean(last_vals) - mean(prev_vals)) >= 2.0:
                sudden = True

        # Improvement/decline over full period vs previous same length (simple heuristic)
        # Get averages for last half vs first half
        half = len(moods)//2
        improvement = 'stable'
        if half > 0:
            first_half = moods[:half]
            second_half = moods[half:]
            if second_half and mean(second_half) - mean(first_half) >= 1.0:
                improvement = 'improving'
            elif second_half and mean(first_half) - mean(second_half) >= 1.0:
                improvement = 'declining'

        # Risk level heuristic
        crisis_count = count_crisis_messages(user_id, days)
        risk_level = 'low'
        if crisis_count > 0 or (avg_mood is not None and avg_mood <= 3):
            risk_level = 'high'
        elif avg_mood is not None and avg_mood <= 5:
            risk_level = 'moderate'

        # Personalized recommendation (simple rule-based)
        recommendation = 'Keep engaging and try breathing exercises.'
        if risk_level == 'high':
            recommendation = 'High risk detected: consider contacting a support person or professional and use crisis resources.'
        elif most_freq_label == 'anxious':
            recommendation = 'Try grounding and breathing exercises; limit caffeine and consider short walks.'

        # Last analysis timestamp
        last_ts = last_conversation_timestamp(user_id)
        last_ts_str = last_ts.isoformat() if last_ts else None

        report = {
            'dominant_emotion': dominant,
            'risk_level': risk_level,
            'emotion_distribution': distribution,
            'emotion_history': [],  # Could be populated by aggregating convs per day
            'mood_trend': get_mood_trend(user_id, 30),
            'sentiment_ratio': sentiments,
            'emotional_stability': round(stability, 2) if stability else 0.0,
            'most_frequent_emotion': most_freq_label,
            'sudden_change_detected': sudden,
            'improvement_status': improvement,
            'analyzed_messages': total,
            'last_analysis_timestamp': last_ts_str,
            'personalized_recommendation': recommendation,
            'risk_alert': True if risk_level == 'high' else False
        }

        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/report/{user_id}")
async def download_report(user_id: str, days: int = 30, current_user: dict = Depends(get_current_user)):
    # Check if the requested user_id matches the authenticated user's ID
    if user_id != current_user['id']:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to access this user's report"
        )

    try:
        report = await user_statistics_extended(user_id, days)
        # Return as JSON with an attachment header
        from fastapi.responses import JSONResponse
        filename = f"mh_report_{user_id}.json"
        headers = {"Content-Disposition": f"attachment; filename=\"{filename}\""}
        return JSONResponse(content=report, headers=headers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Mental Health Chatbot API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Mental Health Chatbot API",
        "docs": "/docs",
        "endpoints": {
            "chat": "POST /chat",
            "history": "GET /history/{user_id}",
            "mood_trend": "GET /mood-trend/{user_id}",
            "stats": "GET /stats/{user_id}",
            "health": "GET /health"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

from database import get_user_by_id, get_user_by_email # Import get_user_by_email as well

@app.get("/debug/user/{user_identifier}")
async def debug_user_status(user_identifier: str):
    """Debug endpoint to check if a user exists by ID or email."""
    user = get_user_by_id(user_identifier)
    if user:
        return {"status": "User found by ID", "user_id": user['id'], "email": user['email']}
    
    user = get_user_by_email(user_identifier)
    if user:
        return {"status": "User found by email", "user_id": user['id'], "email": user['email']}

    return {"status": "User not found", "identifier": user_identifier}
