"""
Adaptive communication style based on user's emotional state
"""
from typing import Dict, Optional
from collections import Counter

class AdaptiveCommunication:
    """Adapts communication style to user's emotional state"""
    
    def __init__(self):
        # Communication style variations
        self.communication_styles = {
            "gentle": {
                "opening": ["I want you to know", "I understand", "I hear you"],
                "connectors": ["and that's okay", "that's completely valid", "you're not alone in this"],
                "questions": ["What would feel helpful right now?", "How does that feel to you?"],
                "validation": ["Your feelings make sense", "That sounds really difficult", "I can see why that would be hard"]
            },
            "supportive": {
                "opening": ["I'm here with you", "We can work through this together", "Let's take this step by step"],
                "connectors": ["and we'll figure this out", "together we can", "you've got this"],
                "questions": ["What do you think might help?", "What feels manageable right now?"],
                "validation": ["You're doing your best", "That takes courage", "I believe in your strength"]
            },
            "encouraging": {
                "opening": ["I'm glad you're here", "You're taking important steps", "I see your progress"],
                "connectors": ["and you're growing", "keep going", "you're building skills"],
                "questions": ["What's working well for you?", "What would you like to try next?"],
                "validation": ["You're making progress", "That's a great insight", "I'm proud of you for trying"]
            },
            "calm": {
                "opening": ["Let's slow this down", "Take a breath with me", "We can pause here"],
                "connectors": ["and breathe", "one step at a time", "there's no rush"],
                "questions": ["Can you feel your breath?", "What's one thing you notice right now?"],
                "validation": ["It's okay to feel this way", "This moment will pass", "You're safe right now"]
            }
        }
    
    def select_communication_style(self, emotion: str, intensity: float, 
                                  mood_score: int, emotional_pattern: Dict) -> str:
        """Select appropriate communication style"""
        
        # Crisis or very high intensity - use calm, gentle
        if emotion == "crisis" or intensity >= 1.8:
            return "calm"
        
        # High intensity negative emotions - use gentle
        if intensity >= 1.5 and mood_score < 4:
            return "gentle"
        
        # Improving trend - use encouraging
        if emotional_pattern.get('improving', False):
            return "encouraging"
        
        # Medium intensity - use supportive
        if intensity >= 1.2:
            return "supportive"
        
        # Low mood but stable - use gentle
        if mood_score < 4:
            return "gentle"
        
        # Feeling better - use encouraging
        if emotion == "feeling_better":
            return "encouraging"
        
        # Default to supportive
        return "supportive"
    
    def adapt_phrasing(self, base_response: str, style: str, 
                      user_name: Optional[str] = None) -> str:
        """Adapt response phrasing to communication style"""
        if style not in self.communication_styles:
            style = "supportive"
        
        style_data = self.communication_styles[style]
        
        # Add personal touch if name available
        if user_name:
            base_response = base_response.replace("you", f"{user_name}").replace("your", f"{user_name}'s")
        
        # The base response already has good phrasing, so we mainly use style for tone
        # Could enhance this further with more sophisticated text adaptation
        
        return base_response


