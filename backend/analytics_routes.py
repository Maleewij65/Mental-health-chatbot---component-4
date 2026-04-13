"""
Analytics and dashboard routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime, timedelta
from typing import Optional
from models import (
    AnalyticsData, EmotionDistribution, MoodSummary, ConversationStats,
    RiskIndicator, TrendAnalysis, MoodTrack
)
from database import (
    get_mood_timeline, get_emotion_distribution, get_daily_summary,
    get_weekly_summary, get_monthly_summary, get_conversation_statistics,
    get_risk_indicators, get_trend_analysis
)
from auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/timeline")
async def get_mood_timeline_data(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get mood timeline data for line/area charts"""
    try:
        user_id = current_user['id']
        timeline = get_mood_timeline(user_id, start_date, end_date)
        return {
            "user_id": user_id,
            "timeline": timeline
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/emotion-distribution")
async def get_emotion_distribution_data(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get emotion distribution for pie/bar charts"""
    try:
        user_id = current_user['id']
        distribution = get_emotion_distribution(user_id, start_date, end_date)
        return {
            "user_id": user_id,
            "distribution": distribution
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summaries")
async def get_mood_summaries(
    period: str = Query("daily", regex="^(daily|weekly|monthly)$"),
    current_user: dict = Depends(get_current_user)
):
    """Get daily, weekly, or monthly mood summaries"""
    try:
        user_id = current_user['id']
        
        if period == "daily":
            summaries = get_daily_summary(user_id, 30)
        elif period == "weekly":
            summaries = get_weekly_summary(user_id, 12)
        else:
            summaries = get_monthly_summary(user_id, 12)
        
        return {
            "user_id": user_id,
            "period": period,
            "summaries": summaries
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation-stats")
async def get_conversation_statistics_data(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get conversation frequency and duration statistics"""
    try:
        user_id = current_user['id']
        stats = get_conversation_statistics(user_id, start_date, end_date)
        return {
            "user_id": user_id,
            "stats": stats
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/risk-indicators")
async def get_risk_indicators_data(
    days: int = Query(30, ge=7, le=365),
    current_user: dict = Depends(get_current_user)
):
    """Get mental health risk indicators"""
    try:
        user_id = current_user['id']
        indicators = get_risk_indicators(user_id, days)
        return {
            "user_id": user_id,
            "indicators": indicators
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trend-analysis")
async def get_trend_analysis_data(
    period: str = Query("weekly", regex="^(daily|weekly|monthly)$"),
    current_user: dict = Depends(get_current_user)
):
    """Get trend analysis (improvement/decline patterns)"""
    try:
        user_id = current_user['id']
        analysis = get_trend_analysis(user_id, period)
        return {
            "user_id": user_id,
            "analysis": analysis
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dashboard")
async def get_full_analytics_dashboard(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get complete analytics dashboard data"""
    try:
        user_id = current_user['id']
        
        # Set default date range (last 30 days)
        if not end_date:
            end_date = datetime.now().date().isoformat()
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).date().isoformat()
        
        # Fetch all analytics data
        timeline = get_mood_timeline(user_id, start_date, end_date)
        emotion_dist = get_emotion_distribution(user_id, start_date, end_date)
        daily_summary = get_daily_summary(user_id, 30)
        weekly_summary = get_weekly_summary(user_id, 12)
        monthly_summary = get_monthly_summary(user_id, 12)
        conv_stats = get_conversation_statistics(user_id, start_date, end_date)
        risk_indicators = get_risk_indicators(user_id, 30)
        trend_analysis = get_trend_analysis(user_id, "weekly")
        
        return {
            "user_id": user_id,
            "date_range": {
                "start_date": start_date,
                "end_date": end_date
            },
            "mood_timeline": timeline,
            "emotion_distribution": emotion_dist,
            "daily_summary": daily_summary,
            "weekly_summary": weekly_summary,
            "monthly_summary": monthly_summary,
            "conversation_stats": conv_stats,
            "risk_indicators": risk_indicators,
            "trend_analysis": trend_analysis
        }
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Analytics dashboard error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

