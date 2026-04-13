"""
Advanced NLP-based emotion detection and sentiment analysis
"""
import re
from typing import Dict, List, Tuple
from collections import Counter
import math

class NLPEmotionDetector:
    """Advanced emotion detection using NLP techniques"""
    
    def __init__(self):
        # Expanded emotion lexicons with intensity markers
        self.emotion_patterns = {
            "crisis": {
                "keywords": [
                    "suicide", "kill myself", "want to die", "end my life", 
                    "self-harm", "hurt myself", "better off dead", "can't go on",
                    "no point living", "end it all", "not worth it"
                ],
                "intensity_boosters": ["really", "seriously", "actually", "truly"],
                "priority": 10
            },
            "express_anxiety": {
                "keywords": [
                    "anxious", "anxiety", "worried", "worry", "nervous", 
                    "panic", "scared", "fear", "afraid", "terrified",
                    "overwhelmed", "racing thoughts", "can't breathe",
                    "heart pounding", "sweating", "shaking", "dread",
                    "apprehensive", "uneasy", "restless", "on edge"
                ],
                "intensity_boosters": ["very", "extremely", "really", "so"],
                "context_words": ["work", "school", "test", "presentation", "meeting"],
                "priority": 8
            },
            "express_depression": {
                "keywords": [
                    "depressed", "sad", "hopeless", "empty", "numb", 
                    "crying", "worthless", "meaningless", "give up",
                    "no energy", "can't get out of bed", "nothing matters",
                    "no motivation", "down", "low", "blue", "melancholy",
                    "despair", "helpless", "useless", "burden"
                ],
                "intensity_boosters": ["very", "extremely", "deeply", "so"],
                "context_words": ["life", "future", "myself", "everything"],
                "priority": 9
            },
            "express_stress": {
                "keywords": [
                    "stress", "stressed", "overwhelmed", "pressure", 
                    "too much", "can't handle", "exhausted", "burnt out",
                    "swamped", "drowning", "pressed", "strained",
                    "tension", "pressure", "deadline", "overloaded"
                ],
                "intensity_boosters": ["very", "extremely", "so", "really"],
                "context_words": ["work", "job", "deadline", "project", "exam"],
                "priority": 7
            },
            "express_loneliness": {
                "keywords": [
                    "lonely", "alone", "isolated", "disconnected", 
                    "no friends", "nobody", "abandoned", "left out",
                    "no one understands", "by myself", "isolated",
                    "unwanted", "rejected", "excluded"
                ],
                "intensity_boosters": ["very", "so", "really", "extremely"],
                "context_words": ["friends", "family", "people", "relationship"],
                "priority": 7
            },
            "feeling_better": {
                "keywords": [
                    "feel better", "feeling better", "improved", "helped", 
                    "thank you", "thanks", "grateful", "appreciate",
                    "doing well", "good day", "feeling good", "much better",
                    "progress", "improving", "optimistic", "hopeful",
                    "happy", "joy", "pleased", "satisfied", "content"
                ],
                "intensity_boosters": ["much", "so", "really", "very"],
                "priority": 6
            },
            "greet": {
                "keywords": [
                    "hello", "hi", "hey", "good morning", "good evening", 
                    "greetings", "good afternoon", "good night", "howdy"
                ],
                "priority": 5
            }
        }
        
        # Negation words that reverse sentiment
        self.negation_words = {
            "not", "no", "never", "none", "nobody", "nothing", 
            "nowhere", "neither", "cannot", "can't", "don't", 
            "won't", "wouldn't", "shouldn't", "isn't", "aren't"
        }
        
        # Intensity modifiers
        self.intensity_modifiers = {
            "very": 1.3, "extremely": 1.5, "really": 1.2, "so": 1.2,
            "quite": 1.1, "pretty": 1.1, "somewhat": 0.8, "a bit": 0.7,
            "slightly": 0.6, "a little": 0.7
        }
    
    def preprocess_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove punctuation for matching (but keep for context)
        return text.strip()
    
    def calculate_sentiment_score(self, text: str) -> float:
        """
        Calculate sentiment score (-1 to 1)
        -1 = very negative, 0 = neutral, 1 = very positive
        """
        # Positive indicators
        positive_words = {
            "good", "great", "excellent", "wonderful", "amazing", "fantastic",
            "happy", "joy", "pleased", "satisfied", "content", "grateful",
            "better", "improved", "progress", "hope", "optimistic"
        }
        
        # Negative indicators
        negative_words = {
            "bad", "terrible", "awful", "horrible", "worst", "hate",
            "sad", "angry", "frustrated", "disappointed", "worried",
            "anxious", "depressed", "stressed", "lonely", "hopeless"
        }
        
        words = set(text.split())
        positive_count = len(words & positive_words)
        negative_count = len(words & negative_words)
        
        # Check for negations
        text_lower = text.lower()
        for neg_word in self.negation_words:
            if neg_word in text_lower:
                # If negation is near positive words, flip sentiment
                if positive_count > 0:
                    negative_count += positive_count
                    positive_count = 0
        
        total = positive_count + negative_count
        if total == 0:
            return 0.0
        
        # Normalize to -1 to 1
        score = (positive_count - negative_count) / max(total, 1)
        return max(-1.0, min(1.0, score))
    
    def detect_emotions(self, text: str) -> List[Tuple[str, float, float]]:
        """
        Detect multiple emotions with confidence scores
        Returns: List of (emotion, confidence, intensity) tuples
        """
        text_lower = self.preprocess_text(text)
        words = set(text_lower.split())
        results = []
        
        for emotion, pattern_data in self.emotion_patterns.items():
            confidence = 0.0
            intensity = 1.0
            
            # Check keyword matches
            keyword_matches = sum(1 for kw in pattern_data["keywords"] if kw in text_lower)
            
            if keyword_matches > 0:
                # Base confidence from keyword matches
                confidence = min(0.9, 0.4 + (keyword_matches * 0.15))
                
                # Boost confidence if context words present
                if "context_words" in pattern_data:
                    context_matches = sum(1 for cw in pattern_data["context_words"] if cw in text_lower)
                    confidence += min(0.2, context_matches * 0.05)
                
                # Check for intensity boosters
                if "intensity_boosters" in pattern_data:
                    intensity_matches = sum(
                        1 for ib in pattern_data["intensity_boosters"] 
                        if ib in text_lower
                    )
                    if intensity_matches > 0:
                        intensity = 1.0 + (intensity_matches * 0.2)
                
                # Apply intensity modifiers
                for modifier, multiplier in self.intensity_modifiers.items():
                    if modifier in text_lower:
                        intensity *= multiplier
                
                # Check for negation (reduces confidence)
                for neg_word in self.negation_words:
                    if neg_word in text_lower:
                        # Check if negation is near emotion keywords
                        neg_pos = text_lower.find(neg_word)
                        for kw in pattern_data["keywords"]:
                            kw_pos = text_lower.find(kw)
                            if kw_pos != -1 and abs(neg_pos - kw_pos) < 10:
                                confidence *= 0.3
                                break
                
                # Priority boost for crisis
                if emotion == "crisis":
                    confidence = min(0.99, confidence + 0.1)
                
                if confidence > 0.3:  # Threshold for inclusion
                    results.append((emotion, confidence, intensity))
        
        # Sort by confidence * priority
        priority_map = {e: d["priority"] for e, d in self.emotion_patterns.items()}
        results.sort(key=lambda x: x[1] * priority_map.get(x[0], 1), reverse=True)
        
        return results
    
    def get_primary_emotion(self, text: str) -> Tuple[str, float]:
        """
        Get the primary emotion detected
        Returns: (emotion, confidence)
        """
        emotions = self.detect_emotions(text)
        
        if not emotions:
            # Fallback: use sentiment analysis
            sentiment = self.calculate_sentiment_score(text)
            if sentiment < -0.3:
                return "express_depression", 0.6
            elif sentiment > 0.3:
                return "feeling_better", 0.6
            else:
                return "general", 0.5
        
        primary_emotion, confidence, _ = emotions[0]
        return primary_emotion, min(0.99, confidence)
    
    def get_emotion_intensity(self, text: str, emotion: str) -> float:
        """Get intensity level for a specific emotion (0-2 scale)"""
        emotions = self.detect_emotions(text)
        for em, conf, intensity in emotions:
            if em == emotion:
                return intensity
        return 1.0
    
    def extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases that might be important"""
        # Simple extraction: look for patterns
        phrases = []
        
        # "I feel X" patterns
        feel_pattern = r"i (feel|am feeling|feel like) ([^.!?]+)"
        matches = re.findall(feel_pattern, text.lower())
        for match in matches:
            phrases.append(match[1].strip())
        
        # "because" clauses
        because_pattern = r"because ([^.!?]+)"
        matches = re.findall(because_pattern, text.lower())
        phrases.extend([m.strip() for m in matches])
        
        return phrases[:3]  # Return top 3 phrases
    
    def is_tip_request(self, text: str) -> bool:
        """Detect if user is asking for tips, suggestions, or advice"""
        text_lower = text.lower()
        
        tip_keywords = [
            "tip", "tips", "suggest", "suggestion", "suggestions",
            "advice", "help", "how to", "what can i", "what should i",
            "recommend", "recommendation", "technique", "techniques",
            "exercise", "exercises", "method", "methods", "way to",
            "ways to", "strategy", "strategies", "coping", "manage",
            "deal with", "handle", "stay calm", "calm down", "relax"
        ]
        
        request_patterns = [
            r"can you (suggest|give|provide|share|tell me)",
            r"could you (suggest|give|provide|share|tell me)",
            r"i need (tips|advice|help|suggestions)",
            r"give me (tips|advice|suggestions)",
            r"tell me (how|what|ways)",
            r"show me (how|what|ways)",
            r"what (tips|advice|suggestions|techniques)",
            r"any (tips|advice|suggestions)",
        ]
        
        # Check for tip keywords
        if any(keyword in text_lower for keyword in tip_keywords):
            return True
        
        # Check for request patterns
        for pattern in request_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def extract_tip_topic(self, text: str, current_intent: str) -> str:
        """Extract what kind of tips the user is asking for"""
        text_lower = text.lower()
        
        # Map keywords to emotions/intents
        topic_mapping = {
            "anxiety": ["anxious", "anxiety", "worried", "worry", "nervous", "panic", "calm", "calm down"],
            "depression": ["depressed", "sad", "down", "hopeless", "better", "improve"],
            "stress": ["stress", "stressed", "overwhelmed", "pressure", "relax"],
            "loneliness": ["lonely", "alone", "isolated", "connection", "connect"],
        }
        
        # Check which topic matches
        for topic, keywords in topic_mapping.items():
            if any(keyword in text_lower for keyword in keywords):
                return topic
        
        # Return current intent if no specific topic found
        intent_mapping = {
            "express_anxiety": "anxiety",
            "express_depression": "depression",
            "express_stress": "stress",
            "express_loneliness": "loneliness",
        }
        
        return intent_mapping.get(current_intent, "general")


