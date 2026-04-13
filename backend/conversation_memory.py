"""
Conversation memory and context management
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from database import get_conversation_history, get_db_connection
from psycopg2.extras import RealDictCursor

class ConversationMemory:
    """Manages conversation context and memory"""
    
    def __init__(self):
        self.max_context_length = 5  # Remember last 5 exchanges
    
    def get_recent_context(self, user_id: str, limit: int = 5) -> List[Dict]:
        """Get recent conversation context"""
        try:
            history = get_conversation_history(user_id, limit)
            # Reverse to get chronological order (oldest first)
            return list(reversed(history))
        except Exception as e:
            print(f"[WARNING] Error getting conversation context: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def extract_key_topics(self, context: List[Dict]) -> List[str]:
        """Extract key topics from conversation history"""
        topics = []
        for exchange in context:
            user_msg = exchange.get('user_message', '').lower()
            # Extract potential topics (simple keyword extraction)
            # Could be enhanced with NLP
            if 'work' in user_msg or 'job' in user_msg:
                topics.append('work')
            if 'school' in user_msg or 'study' in user_msg or 'exam' in user_msg:
                topics.append('school')
            if 'family' in user_msg or 'parent' in user_msg:
                topics.append('family')
            if 'friend' in user_msg or 'relationship' in user_msg:
                topics.append('relationships')
            if 'health' in user_msg or 'sleep' in user_msg:
                topics.append('health')
        return list(set(topics))  # Remove duplicates
    
    def detect_emotional_pattern(self, context: List[Dict]) -> Dict:
        """Detect patterns in emotional state"""
        if not context:
            return {'trend': 'stable', 'dominant_emotion': 'general', 'improving': False}
        
        emotions = [ex.get('intent', 'general') for ex in context]
        mood_scores = [ex.get('mood_score', 5) for ex in context if ex.get('mood_score')]
        
        # Calculate trend
        if len(mood_scores) >= 2:
            recent_avg = sum(mood_scores[-3:]) / len(mood_scores[-3:])
            earlier_avg = sum(mood_scores[:3]) / len(mood_scores[:3]) if len(mood_scores) >= 3 else recent_avg
            improving = recent_avg > earlier_avg + 0.5
            declining = recent_avg < earlier_avg - 0.5
        else:
            improving = False
            declining = False
        
        # Most common emotion
        from collections import Counter
        emotion_counts = Counter(emotions)
        dominant_emotion = emotion_counts.most_common(1)[0][0] if emotion_counts else 'general'
        
        trend = 'improving' if improving else ('declining' if declining else 'stable')
        
        return {
            'trend': trend,
            'dominant_emotion': dominant_emotion,
            'improving': improving,
            'recent_mood_avg': sum(mood_scores[-3:]) / len(mood_scores[-3:]) if mood_scores else 5.0
        }
    
    def get_conversation_summary(self, user_id: str) -> Dict:
        """Get summary of conversation context"""
        context = self.get_recent_context(user_id, self.max_context_length)
        topics = self.extract_key_topics(context)
        pattern = self.detect_emotional_pattern(context)
        
        return {
            'recent_exchanges': context,
            'key_topics': topics,
            'emotional_pattern': pattern,
            'conversation_length': len(context)
        }

