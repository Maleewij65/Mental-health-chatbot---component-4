"""
Digital Twin API routes - Virtual emotional mirror and self-awareness insights
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from models import *
from database import (
    get_mood_timeline, get_emotion_distribution, get_daily_summary,
    get_weekly_summary, get_risk_indicators, get_trend_analysis
)
from auth import get_current_user

router = APIRouter(prefix="/digital-twin", tags=["digital-twin"])

def calculate_emotional_stability(mood_data, emotional_variability):
    """Calculate emotional stability score (0-1)"""
    if not mood_data:
        return 0.7  # Default neutral stability
    
    # Calculate stability based on mood variance
    avg_mood = sum(d.get('mood_score', 5) for d in mood_data) / len(mood_data)
    variance = sum((d.get('mood_score', 5) - avg_mood) ** 2 for d in mood_data) / len(mood_data)
    
    # Convert variance to stability (lower variance = higher stability)
    stability = max(0, min(1, 1 - (variance / 25)))
    
    # Factor in emotional variability
    final_stability = (stability + (1 - emotional_variability)) / 2
    
    return round(final_stability, 2)

def get_current_emotion_state(emotions: List[Dict]) -> Dict:
    """Determine current emotional state from recent messages"""
    if not emotions:
        return {'emotion': 'neutral', 'intensity': 0.5, 'description': 'Balanced'}
    
    # Get most recent emotion
    recent_emotions = emotions[:5]  # Last 5 emotions
    emotion_counts = {}
    total_confidence = 0
    
    for e in recent_emotions:
        emotion = e.get('intent', 'neutral')
        confidence = e.get('confidence', 0.5)
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + confidence
        total_confidence += confidence
    
    # Find dominant emotion
    dominant = max(emotion_counts, key=emotion_counts.get)
    avg_confidence = emotion_counts[dominant] / len(recent_emotions) if recent_emotions else 0.5
    
    # Map to display emotion
    emotion_map = {
        'express_depression': {'emotion': 'sad', 'color': '#5C6BC0'},
        'express_anxiety': {'emotion': 'anxious', 'color': '#FF9800'},
        'express_stress': {'emotion': 'stressed', 'color': '#E57373'},
        'feeling_better': {'emotion': 'calm', 'color': '#4CAF50'},
        'general': {'emotion': 'neutral', 'color': '#90CAF9'},
        'crisis': {'emotion': 'stressed', 'color': '#E57373'},
    }
    
    mapped = emotion_map.get(dominant, emotion_map['general'])
    
    return {
        'emotion': mapped['emotion'],
        'intensity': round(avg_confidence, 2),
        'description': f"Your emotional state shows {mapped['emotion']} patterns"
    }

def determine_risk_level(risk_indicators: List[Dict], crisis_count: int) -> Dict:
    """Determine overall risk level from indicators"""
    high_risk_count = sum(1 for i in risk_indicators if i.get('level') == 'high')
    
    if crisis_count > 0 or high_risk_count >= 2:
        level = 'high'
        status = 'Elevated Risk'
        message = 'Consider reaching out to a mental health professional or trusted support person.'
    elif high_risk_count >= 1:
        level = 'moderate'
        status = 'Moderate Risk'
        message = 'Continue monitoring your wellbeing and practicing self-care strategies.'
    else:
        level = 'low'
        status = 'Low Risk'
        message = 'Your emotional patterns appear stable. Keep maintaining healthy habits.'
    
    return {'level': level, 'status': status, 'message': message}

def calculate_emotional_variance(mood_data: List[Dict]) -> float:
    """Calculate emotional variance from mood data (0-1, where 1 is highly volatile)"""
    if not mood_data or len(mood_data) < 2:
        return 0.3  # Default moderate variance
    
    mood_scores = [d.get('mood_score', 5) for d in mood_data]
    avg_mood = sum(mood_scores) / len(mood_scores)
    variance = sum((m - avg_mood) ** 2 for m in mood_scores) / len(mood_scores)
    
    # Normalize variance to 0-1 scale (variance of 25 would be max volatility)
    normalized_variance = min(1.0, variance / 25)
    return round(normalized_variance, 2)

def get_recent_dominant_intents(daily_summary: List[Dict], limit: int = 5) -> List[str]:
    """Extract recent dominant intents from daily summary"""
    if not daily_summary:
        return []
    
    intent_counts = {}
    for d in daily_summary[:limit]:
        intent = d.get('dominant_emotion', 'general')
        intent_counts[intent] = intent_counts.get(intent, 0) + 1
    
    # Return intents sorted by frequency
    sorted_intents = sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)
    return [intent for intent, count in sorted_intents]

def count_stress_mentions(emotion_data: List[Dict], days: int = 30) -> int:
    """Count stress-related mentions in the given period"""
    stress_keywords = ['stress', 'stressed', 'anxiety', 'anxious', 'worried', 'overwhelmed']
    count = 0
    
    for e in emotion_data:
        intent = e.get('intent', '').lower()
        if any(keyword in intent for keyword in stress_keywords):
            count += 1
    
    return count

def generate_personal_recommendations(
    current_emotion: str,
    stability_score: float,
    risk_level: str,
    emotional_variance: float,
    recent_dominant_intents: List[str],
    stress_frequency: int,
    crisis_count: int
) -> List[Dict]:
    """
    Generate personalized recommendations based on emotional metrics.
    Uses CBT and DBT evidence-based techniques.
    """
    recommendations = []
    
    # Determine primary emotional state from intents
    has_anxiety = any(i in ['anxiety', 'anxious', 'express_anxiety'] for i in recent_dominant_intents)
    has_depression = any(i in ['depression', 'sad', 'express_depression'] for i in recent_dominant_intents)
    has_stress = any(i in ['stress', 'stressed', 'express_stress'] for i in recent_dominant_intents)
    has_mixed = len(set(recent_dominant_intents)) > 2 if recent_dominant_intents else False
    
    # Track which categories we've already added to avoid duplicates
    added_categories = set()
    
    # ===== HIGH RISK HANDLING =====
    if risk_level == 'high' or crisis_count > 0:
        recommendations.append({
            'category': 'Safety',
            'title': 'Professional Support',
            'description': 'Your wellbeing is important. Consider reaching out to a mental health professional.',
            'steps': [
                'Contact a therapist or counselor',
                'Reach out to a trusted friend or family member',
                'Call a crisis helpline if needed'
            ],
            'priority': 'high'
        })
        added_categories.add('safety')
    
    # ===== ANXIETY DOMINANT: Prioritize grounding and breathing =====
    if has_anxiety and 'cognitive' not in added_categories:
        recommendations.append({
            'category': 'Mindfulness',
            'title': 'Grounding Techniques for Anxiety',
            'description': 'When anxiety feels overwhelming, grounding exercises can help bring you back to the present moment.',
            'steps': [
                'Try the 5-4-3-2-1 technique: Name 5 things you see, 4 you hear, 3 you feel, 2 you smell, 1 you taste',
                'Practice box breathing: Inhale 4 seconds, hold 4, exhale 4, hold 4',
                'Use the "STOP" method: Stop, Take a breath, Observe, Proceed'
            ],
            'priority': 'high'
        })
        added_categories.add('mindfulness')
    
    if has_anxiety and 'physiological' not in added_categories:
        recommendations.append({
            'category': 'Physiological',
            'title': 'Calming Breathing Exercises',
            'description': 'Deep breathing activates your parasympathetic nervous system, reducing anxiety.',
            'steps': [
                '4-7-8 Breathing: Inhale 4 seconds, hold 7, exhale 8 seconds',
                'Practice for 3-5 minutes when you notice anxiety rising',
                'Place one hand on your chest, one on belly - breathe so belly moves'
            ],
            'priority': 'high'
        })
        added_categories.add('physiological')
    
    # ===== SADNESS/WITHDRAWAL DOMINANT: Prioritize behavioral activation =====
    if has_depression and 'behavioral' not in added_categories:
        recommendations.append({
            'category': 'Behavioral',
            'title': 'Behavioral Activation',
            'description': 'Engaging in activities, even small ones, can improve mood by breaking the cycle of withdrawal.',
            'steps': [
                'Start with one small pleasurable activity daily (listen to music, short walk)',
                'Schedule brief social contact - even a text to a friend counts',
                'Break tasks into small, manageable steps'
            ],
            'priority': 'high'
        })
        added_categories.add('behavioral')
    
    # ===== MIXED EMOTIONS/VOLATILITY: Prioritize journaling and cognitive restructuring =====
    if (has_mixed or emotional_variance > 0.5) and 'cognitive' not in added_categories:
        recommendations.append({
            'category': 'Cognitive',
            'title': 'Thought Tracking & Journaling',
            'description': 'Writing down your thoughts helps create distance from them and identify patterns.',
            'steps': [
                'Keep a daily mood journal: Note triggers, thoughts, emotions, and behaviors',
                'Use the "Thought Record" format: Situation → Automatic Thought → Emotion → Evidence For/Against → Balanced Thought',
                'Review entries weekly to identify recurring themes'
            ],
            'priority': 'medium'
        })
        added_categories.add('cognitive')
    
    if (has_mixed or emotional_variance > 0.5) and 'emotional_labeling' not in added_categories:
        recommendations.append({
            'category': 'Cognitive',
            'title': 'Emotional Labeling',
            'description': 'Naming your emotions precisely can reduce their intensity.',
            'steps': [
                'Instead of "I feel bad," try "I feel disappointed and frustrated"',
                'Use the emotion wheel to find more specific words',
                'Notice where emotions appear in your body'
            ],
            'priority': 'medium'
        })
        added_categories.add('emotional_labeling')
    
    # ===== HIGH STRESS: Emphasize problem-solving =====
    if has_stress and stability_score < 0.6 and 'problem_solving' not in added_categories:
        recommendations.append({
            'category': 'Behavioral',
            'title': 'Structured Problem-Solving',
            'description': 'Breaking down stressors into actionable steps reduces feeling overwhelmed.',
            'steps': [
                'List all current stressors on paper',
                'Categorize: What can I control? What must I accept?',
                'For each controllable item: Define problem → Generate solutions → Choose one → Implement → Review'
            ],
            'priority': 'high'
        })
        added_categories.add('problem_solving')
    
    # ===== STRESS with moderate stability: Lifestyle adjustments =====
    if has_stress and stability_score >= 0.5 and 'lifestyle' not in added_categories:
        recommendations.append({
            'category': 'Lifestyle',
            'title': 'Stress Reduction Habits',
            'description': 'Small daily habits can build resilience against stress.',
            'steps': [
                'Establish a consistent sleep schedule - aim for 7-8 hours',
                'Limit caffeine and screen time before bed',
                'Add 15-20 minutes of gentle movement daily'
            ],
            'priority': 'medium'
        })
        added_categories.add('lifestyle')
    
    # ===== COGNITIVE RESTRUCTURING (for all when not yet added) =====
    if 'cognitive_restructuring' not in added_categories and len(recommendations) < 5:
        recommendations.append({
            'category': 'Cognitive',
            'title': 'Cognitive Restructuring',
            'description': 'Challenge and reframe unhelpful thought patterns using CBT techniques.',
            'steps': [
                'Identify "cognitive distortions" (catastrophizing, all-or-nothing thinking, mind-reading)',
                'Ask: "What evidence supports this thought? What evidence contradicts it?"',
                'Create a more balanced, realistic alternative thought'
            ],
            'priority': 'medium'
        })
        added_categories.add('cognitive_restructuring')
    
    # ===== DECATASTROPHIZING =====
    if has_anxiety and 'decatastrophizing' not in added_categories and len(recommendations) < 6:
        recommendations.append({
            'category': 'Cognitive',
            'title': 'Decatastrophizing',
            'description': 'Reduce anxiety by examining the realistic likelihood and impact of feared outcomes.',
            'steps': [
                'Ask: "What\'s the worst that could actually happen?"',
                'Rate the probability (0-100%) and your ability to cope (0-100%)',
                'Consider: "If it did happen, how would I handle it?" and "What would I do tomorrow?"'
            ],
            'priority': 'medium'
        })
        added_categories.add('decatastrophizing')
    
    # ===== PROGRESSIVE MUSCLE RELAXATION =====
    if 'progressive_muscle' not in added_categories and len(recommendations) < 6:
        recommendations.append({
            'category': 'Physiological',
            'title': 'Progressive Muscle Relaxation',
            'description': 'Systematically tensing and relaxing muscle groups reduces physical tension associated with stress.',
            'steps': [
                'Start at your toes: tense for 5 seconds, release for 10, notice the difference',
                'Work up through legs, abdomen, arms, face',
                'Practice for 10-15 minutes daily or when feeling tense'
            ],
            'priority': 'low'
        })
        added_categories.add('progressive_muscle')
    
    # ===== OPPOSITE ACTION (DBT technique for withdrawal/avoidance) =====
    if has_depression and 'opposite_action' not in added_categories and len(recommendations) < 7:
        recommendations.append({
            'category': 'Behavioral',
            'title': 'Opposite Action',
            'description': 'When emotion urges avoidance, doing the opposite can break the cycle.',
            'steps': [
                'Notice the urge to withdraw or avoid',
                'Ask: "Is acting on this urge effective in the long run?"',
                'If not, do the opposite - engage in the activity even if motivation is low'
            ],
            'priority': 'medium'
        })
        added_categories.add('opposite_action')
    
    # ===== EXPOSURE to avoided situations =====
    if has_depression and 'exposure' not in added_categories and len(recommendations) < 7:
        recommendations.append({
            'category': 'Behavioral',
            'title': 'Gradual Exposure',
            'description': 'Gradually facing avoided situations reduces their power and builds confidence.',
            'steps': [
                'Create a list of avoided activities ranked from least to most anxiety-provoking',
                'Start with the easiest - practice even if anxious',
                'Notice that anxiety decreases with repeated exposure'
            ],
            'priority': 'medium'
        })
        added_categories.add('exposure')
    
    # ===== MINDFULNESS EXERCISES =====
    if 'mindfulness_exercise' not in added_categories and len(recommendations) < 7:
        recommendations.append({
            'category': 'Mindfulness',
            'title': 'Short Mindfulness Practice',
            'description': 'Brief mindfulness exercises can be integrated into your day.',
            'steps': [
                'Body scan: Slowly notice sensations from head to toe for 3 minutes',
                'Mindful eating: Fully experience one meal item - taste, texture, smell',
                'Loving-kindness: Silently repeat "May I be happy, may I be healthy" to yourself'
            ],
            'priority': 'low'
        })
        added_categories.add('mindfulness_exercise')
    
    # ===== SLEEP HYGIENE =====
    if 'sleep_hygiene' not in added_categories:
        recommendations.append({
            'category': 'Lifestyle',
            'title': 'Sleep Hygiene',
            'description': 'Quality sleep is foundational to emotional regulation.',
            'steps': [
                'Keep consistent sleep/wake times, even on weekends',
                'Create a relaxing pre-sleep routine (no screens 30 min before bed)',
                'Keep your bedroom cool, dark, and quiet'
            ],
            'priority': 'medium'
        })
        added_categories.add('sleep_hygiene')
    
    # ===== PHYSICAL ACTIVITY GUIDANCE =====
    if 'physical_activity' not in added_categories:
        recommendations.append({
            'category': 'Lifestyle',
            'title': 'Physical Activity for Wellbeing',
            'description': 'Movement releases endorphins and improves mood.',
            'steps': [
                'Aim for 30 minutes moderate activity most days (can be broken into 10-min segments)',
                'Even short walks can boost mood',
                'Choose activities you enjoy to make it sustainable'
            ],
            'priority': 'medium'
        })
        added_categories.add('physical_activity')
    
    # ===== ROUTINE STRUCTURE =====
    if 'routine' not in added_categories:
        recommendations.append({
            'category': 'Lifestyle',
            'title': 'Structured Daily Routine',
            'description': 'A predictable routine provides stability and reduces decision fatigue.',
            'steps': [
                'Start with consistent wake time and morning routine',
                'Schedule work/rest breaks throughout the day',
                'Include at least one pleasant activity daily'
            ],
            'priority': 'low'
        })
        added_categories.add('routine')
    
    # Sort by priority: high, medium, low
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    recommendations.sort(key=lambda x: priority_order.get(x.get('priority', 'low'), 2))
    
    # Limit to top 8 recommendations
    return recommendations[:8]

@router.get("/")
async def get_digital_twin(
    days: int = Query(30, ge=7, le=365),
    current_user: dict = Depends(get_current_user)
):
    """Get complete Digital Twin data - virtual emotional mirror"""
    try:
        user_id = current_user['id']
        
        # Fetch data from database
        mood_timeline = get_mood_timeline(user_id, days=days)
        emotion_dist = get_emotion_distribution(user_id, days=days)
        daily_summary = get_daily_summary(user_id, days)
        risk_indicators = get_risk_indicators(user_id, days)
        trend = get_trend_analysis(user_id, "weekly")
        
        # Calculate metrics
        # derive variability from the same data so stability will respond to
        # changing mood timelines instead of a hard‑coded constant
        emotional_variance = calculate_emotional_variance(mood_timeline)
        emotional_stability = calculate_emotional_stability(mood_timeline, emotional_variance)
        current_state = get_current_emotion_state(daily_summary)
        
        # Count crisis mentions
        crisis_count = sum(1 for d in daily_summary if d.get('dominant_emotion') == 'crisis')
        
        # (emotional_variance already computed above)
        
        # Get recent dominant intents
        recent_intents = get_recent_dominant_intents(daily_summary, limit=5)
        
        # Count stress mentions
        stress_frequency = count_stress_mentions(daily_summary, days)
        
        risk_assessment = determine_risk_level(risk_indicators, crisis_count)
        
        # Generate personal recommendations based on all emotional metrics
        personal_recommendations = generate_personal_recommendations(
            current_emotion=current_state['emotion'],
            stability_score=emotional_stability,
            risk_level=risk_assessment['level'],
            emotional_variance=emotional_variance,
            recent_dominant_intents=recent_intents,
            stress_frequency=stress_frequency,
            crisis_count=crisis_count
        )
        
        # Generate mood trends
        mood_trends = [
            {
                'label': d.get('date', '')[-3:] if d.get('date') else '',
                'value': float(d.get('mood_score', 5)),
                'date': d.get('date')
            }
            for d in mood_timeline
        ]
        
        # Stress trends (inverted relationship with positive emotions)
        stress_trends = [
            {
                'label': d.get('date', '')[-3:] if d.get('date') else '',
                'value': max(0, min(10, 10 - float(d.get('mood_score', 5)) + (len(stress_trends) % 3))),
                'date': d.get('date')
            }
            for d in mood_timeline
        ]
        
        # Emotional fluctuations (variance in daily moods)
        fluctuations = []
        for i, d in enumerate(mood_timeline):
            fluctuation = abs(float(d.get('mood_score', 5)) - 5) * 2
            fluctuations.append({
                'label': d.get('date', '')[-3:] if d.get('date') else '',
                'value': fluctuation,
                'date': d.get('date')
            })
        
        return {
            "user_id": user_id,
            "current_emotion": current_state['emotion'],
            "emotion_intensity": current_state['intensity'],
            "mental_state_summary": current_state['description'],
            "emotional_stability_score": int(emotional_stability * 100),
            "risk_level": risk_assessment['level'],
            "risk_status": risk_assessment['status'],
            "risk_message": risk_assessment['message'],
            "daily_mood_trends": mood_trends,
            "stress_trends": stress_trends,
            "emotional_fluctuations": fluctuations,
            "personal_recommendations": personal_recommendations,
            "trend_analysis": trend,
            "last_updated": datetime.now().isoformat(),
            "data_period_days": days
        }
        
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[ERROR] Digital Twin error: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/avatar")
async def get_emotional_avatar(
    current_user: dict = Depends(get_current_user)
):
    """Get current emotional avatar state"""
    try:
        user_id = current_user['id']
        daily_summary = get_daily_summary(user_id, days=7)
        current_state = get_current_emotion_state(daily_summary)
        
        return {
            "emotion": current_state['emotion'],
            "intensity": current_state['intensity'],
            "description": current_state['description'],
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"[ERROR] Avatar error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stability")
async def get_emotional_stability(
    days: int = Query(7, ge=7, le=90),
    current_user: dict = Depends(get_current_user)
):
    """Get emotional stability score"""
    try:
        user_id = current_user['id']
        mood_timeline = get_mood_timeline(user_id, days=days)
        
        # use the true variance instead of a fixed value
        variance = calculate_emotional_variance(mood_timeline)
        stability = calculate_emotional_stability(mood_timeline, variance)
        
        return {
            "user_id": user_id,
            "stability_score": int(stability * 100),
            "period_days": days,
            "status": "Stable" if stability >= 0.7 else "Moderate" if stability >= 0.5 else "Variable",
            "calculated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"[ERROR] Stability error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
