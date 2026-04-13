from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# Authentication Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: str
    email: str

class UserProfile(BaseModel):
    id: str
    email: str
    full_name: Optional[str]
    created_at: str
    last_login: Optional[str]

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordReset(BaseModel):
    token: str
    new_password: str

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

# Chat Models
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    intent: str
    confidence: float
    timestamp: str
    cbt_technique: str
    mood_score: int
    label: Optional[str] = None

class ConversationHistory(BaseModel):
    id: int
    user_message: str
    bot_response: str
    intent: str
    mood_score: int
    created_at: str

class MoodTrack(BaseModel):
    date: str
    mood_score: int
    intent: str

class UserStats(BaseModel):
    total_conversations: int
    average_mood: float
    mood_trend: List[MoodTrack]
    most_common_emotion: str

# Analytics Models
class EmotionDistribution(BaseModel):
    emotion: str
    count: int
    percentage: float

class MoodSummary(BaseModel):
    period: str  # "daily", "weekly", "monthly"
    date: str
    average_mood: float
    conversation_count: int
    dominant_emotion: str

class ConversationStats(BaseModel):
    total_conversations: int
    total_messages: int
    average_duration_minutes: float
    conversations_per_day: float
    most_active_day: str
    most_active_hour: int

class RiskIndicator(BaseModel):
    indicator: str
    level: str  # "low", "medium", "high"
    value: float
    description: str

class TrendAnalysis(BaseModel):
    period: str
    trend_direction: str  # "improving", "declining", "stable"
    change_percentage: float
    average_mood_change: float

class AnalyticsData(BaseModel):
    mood_timeline: List[MoodTrack]
    emotion_distribution: List[EmotionDistribution]
    daily_summary: List[MoodSummary]
    weekly_summary: List[MoodSummary]
    monthly_summary: List[MoodSummary]
    conversation_stats: ConversationStats
    risk_indicators: List[RiskIndicator]
    trend_analysis: TrendAnalysis