"""
Personalized tips and recommendations based on user patterns
"""
from typing import Dict, List, Optional
from database import get_conversation_history, get_user_stats
from datetime import datetime, timedelta

class PersonalizedTipsGenerator:
    """Generate personalized tips based on user's conversation history and patterns"""
    
    def __init__(self):
        self.tips_database = {
            "express_anxiety": {
                "breathing": [
                    "Try the 4-7-8 breathing technique: inhale for 4 counts, hold for 7, exhale for 8. This activates your body's relaxation response.",
                    "When anxiety hits, try box breathing: 4 counts in, 4 hold, 4 out, 4 hold. Repeat 4 times.",
                    "Practice diaphragmatic breathing - place one hand on your chest, one on your belly. Breathe so only your belly hand moves."
                ],
                "grounding": [
                    "Use the 5-4-3-2-1 technique: Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste.",
                    "Try progressive muscle relaxation: tense and release each muscle group from toes to head.",
                    "Ground yourself by describing your environment in detail - colors, textures, sounds."
                ],
                "cognitive": [
                    "Challenge anxious thoughts with 'What's the evidence?' and 'What's the worst that could happen, and how likely is it?'",
                    "Write down your worries, then categorize them: things you can control vs. things you can't.",
                    "Practice thought-stopping: when anxious thoughts arise, say 'Stop' and redirect to a calming image."
                ]
            },
            "express_depression": {
                "behavioral": [
                    "Start with micro-goals: one tiny action today, even if it's just getting out of bed or drinking water.",
                    "Create a 'done list' instead of a to-do list - write down what you've accomplished, no matter how small.",
                    "Try behavioral activation: schedule one pleasant activity today, even if you don't feel like it."
                ],
                "self_compassion": [
                    "Practice self-compassion: talk to yourself like you would a good friend going through this.",
                    "Remember that depression lies - it tells you things will never get better, but feelings change.",
                    "Acknowledge your strength: you're here, you're reaching out, that takes courage."
                ],
                "routine": [
                    "Establish a simple routine: same wake time, meals, and sleep time, even on difficult days.",
                    "Break tasks into smallest possible steps. 'Clean room' becomes 'pick up one item'.",
                    "Connect with nature: even 5 minutes outside can help regulate mood."
                ]
            },
            "express_stress": {
                "prioritization": [
                    "Use the Eisenhower Matrix: categorize tasks as urgent/important, important/not urgent, urgent/not important, or neither.",
                    "Practice the 2-minute rule: if something takes less than 2 minutes, do it now; otherwise, schedule it.",
                    "Identify your top 3 priorities for today - everything else can wait."
                ],
                "boundaries": [
                    "Learn to say 'no' without explanation. 'I can't commit to that right now' is a complete sentence.",
                    "Set clear work-life boundaries: no checking emails after a certain time.",
                    "Delegate when possible - you don't have to do everything yourself."
                ],
                "relaxation": [
                    "Take regular breaks using the Pomodoro Technique: 25 minutes work, 5 minutes rest.",
                    "Practice mindfulness: spend 5 minutes just noticing your breath without trying to change it.",
                    "Try a body scan: mentally scan from head to toe, noticing tension and releasing it."
                ]
            },
            "express_loneliness": {
                "connection": [
                    "Reach out to someone you haven't talked to in a while - even a simple 'thinking of you' message helps.",
                    "Join a community group or online forum related to your interests - shared interests create natural connections.",
                    "Consider volunteering - helping others often reduces feelings of isolation."
                ],
                "self_connection": [
                    "Practice self-compassion: loneliness is a signal that connection matters to you, which is a strength.",
                    "Engage in activities you enjoy alone - this builds a relationship with yourself.",
                    "Write letters to yourself from a compassionate perspective."
                ],
                "gradual": [
                    "Start small: make eye contact and smile at one person today.",
                    "Practice conversation skills in low-stakes situations: chat with a cashier or barista.",
                    "Join a class or workshop - structured activities make socializing easier."
                ]
            }
        }
    
    def get_personalized_tip(self, user_id: str, current_emotion: str, 
                            conversation_context: List[Dict]) -> Optional[str]:
        """Get a personalized tip based on user's history and current state"""
        try:
            # Use provided context if available, otherwise fetch
            if conversation_context:
                history = conversation_context
            else:
                history = get_conversation_history(user_id, 10)
            
            # Get user's conversation patterns (with timeout protection)
            try:
                stats = get_user_stats(user_id)
            except Exception:
                stats = {'total_conversations': 0, 'average_mood': 5.0}
            
            # Analyze what's been tried before
            previous_responses = [h.get('bot_response', '') for h in history]
            previous_techniques = [h.get('cbt_technique', '') for h in history]
            
            # Determine tip category based on patterns
            tip_category = self._select_tip_category(
                current_emotion, 
                previous_techniques,
                conversation_context
            )
            
            if current_emotion not in self.tips_database:
                return None
            
            if tip_category not in self.tips_database[current_emotion]:
                tip_category = list(self.tips_database[current_emotion].keys())[0]
            
            tips = self.tips_database[current_emotion][tip_category]
            
            # Filter out tips that might have been given recently
            available_tips = [tip for tip in tips if not self._was_recently_used(tip, previous_responses)]
            
            if not available_tips:
                available_tips = tips  # Use all if all were used
            
            import random
            return random.choice(available_tips)
            
        except Exception as e:
            print(f"[WARNING] Error generating personalized tip: {e}")
            return None
    
    def _select_tip_category(self, emotion: str, previous_techniques: List[str], 
                            context: List[Dict]) -> str:
        """Select which category of tips to use"""
        # Analyze what techniques have been used
        technique_keywords = {
            'breathing': ['breathing', 'breathe', 'breath'],
            'grounding': ['grounding', 'ground', 'present'],
            'cognitive': ['thought', 'cognitive', 'reframe', 'challenge'],
            'behavioral': ['behavioral', 'activity', 'action', 'routine'],
            'self_compassion': ['compassion', 'kind', 'gentle'],
            'prioritization': ['priority', 'focus', 'important'],
            'boundaries': ['boundary', 'no', 'limit'],
            'relaxation': ['relax', 'calm', 'peace'],
            'connection': ['connect', 'reach', 'social'],
            'self_connection': ['self', 'yourself', 'alone'],
            'gradual': ['small', 'start', 'step']
        }
        
        # Check what's been used recently
        recent_techniques = ' '.join(previous_techniques[-3:]).lower()
        
        # For anxiety, prefer breathing/grounding if not used recently
        if emotion == "express_anxiety":
            if not any(kw in recent_techniques for kw in technique_keywords['breathing']):
                return 'breathing'
            elif not any(kw in recent_techniques for kw in technique_keywords['grounding']):
                return 'grounding'
            else:
                return 'cognitive'
        
        # For depression, prefer behavioral if mood is low
        elif emotion == "express_depression":
            if context and context[-1].get('mood_score', 5) < 4:
                return 'behavioral'
            elif not any(kw in recent_techniques for kw in technique_keywords['self_compassion']):
                return 'self_compassion'
            else:
                return 'routine'
        
        # For stress, prefer prioritization
        elif emotion == "express_stress":
            if not any(kw in recent_techniques for kw in technique_keywords['prioritization']):
                return 'prioritization'
            elif not any(kw in recent_techniques for kw in technique_keywords['boundaries']):
                return 'boundaries'
            else:
                return 'relaxation'
        
        # For loneliness, prefer connection
        elif emotion == "express_loneliness":
            if not any(kw in recent_techniques for kw in technique_keywords['connection']):
                return 'connection'
            else:
                return 'self_connection'
        
        # Default
        return list(self.tips_database.get(emotion, {}).keys())[0] if emotion in self.tips_database else 'general'
    
    def _was_recently_used(self, tip: str, previous_responses: List[str]) -> bool:
        """Check if a tip was recently given"""
        tip_keywords = set(tip.lower().split()[:5])  # First 5 words
        for response in previous_responses[-3:]:  # Check last 3 responses
            response_words = set(response.lower().split())
            # If 3+ keywords match, likely the same tip
            if len(tip_keywords & response_words) >= 3:
                return True
        return False

