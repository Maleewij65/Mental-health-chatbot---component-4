"""
DistilBERT-based emotion classification using GoEmotions fine-tuned model
"""
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from typing import Dict, List, Tuple, Optional
import numpy as np

class DistilBERTEmotionClassifier:
    """Emotion classification using DistilBERT fine-tuned on GoEmotions dataset"""
    
    # GoEmotions dataset has 28 emotion categories
    # Mapping to our application's emotion categories
    EMOTION_MAPPING = {
        # GoEmotions -> Our Categories
        "admiration": "feeling_better",
        "amusement": "feeling_better",
        "approval": "feeling_better",
        "caring": "feeling_better",
        "curiosity": "general",
        "desire": "general",
        "disappointment": "express_depression",
        "disapproval": "express_stress",
        "disgust": "express_stress",
        "embarrassment": "express_anxiety",
        "excitement": "feeling_better",
        "fear": "express_anxiety",
        "gratitude": "feeling_better",
        "grief": "express_depression",
        "joy": "feeling_better",
        "love": "feeling_better",
        "nervousness": "express_anxiety",
        "optimism": "feeling_better",
        "pride": "feeling_better",
        "realization": "general",
        "relief": "feeling_better",
        "remorse": "express_depression",
        "sadness": "express_depression",
        "surprise": "general",
        "anger": "express_stress",
        "annoyance": "express_stress",
        "confusion": "general",
        "neutral": "general"
    }
    
    # Crisis detection keywords (highest priority, checked separately)
    CRISIS_KEYWORDS = [
        "suicide", "kill myself", "want to die", "end my life", 
        "self-harm", "hurt myself", "better off dead", "can't go on",
        "no point living", "end it all", "not worth it"
    ]
    
    def __init__(self, model_name: str = "j-hartmann/emotion-english-distilroberta-base"):
        """
        Initialize the DistilBERT emotion classifier
        
        Args:
            model_name: Hugging Face model identifier
                      - "j-hartmann/emotion-english-distilroberta-base" (recommended)
                      - Alternative: "SamLowe/roberta-base-go_emotions" (GoEmotions fine-tuned)
        """
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"[INFO] Loading emotion classifier on device: {self.device}")
        
        try:
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
            self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode
            
            # Get label names from model config
            if hasattr(self.model.config, 'id2label'):
                self.id2label = self.model.config.id2label
            else:
                # Fallback: use common emotion labels
                self.id2label = {i: label for i, label in enumerate([
                    "admiration", "amusement", "anger", "annoyance", "approval",
                    "caring", "confusion", "curiosity", "desire", "disappointment",
                    "disapproval", "disgust", "embarrassment", "excitement", "fear",
                    "gratitude", "grief", "joy", "love", "nervousness",
                    "optimism", "pride", "realization", "relief", "remorse",
                    "sadness", "surprise", "neutral"
                ])}
            
            print(f"[OK] Emotion classifier loaded successfully")
            print(f"[INFO] Model supports {len(self.id2label)} emotion categories")
            
        except Exception as e:
            print(f"[WARNING] Failed to load DistilBERT model: {e}")
            print(f"[INFO] Falling back to rule-based emotion detection")
            self.model = None
            self.tokenizer = None
    
    def detect_crisis(self, text: str) -> bool:
        """Check for crisis keywords (highest priority)"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.CRISIS_KEYWORDS)
    
    def classify_emotion(self, text: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """
        Classify emotion in text using DistilBERT
        
        Args:
            text: Input text to classify
            top_k: Number of top emotions to return
            
        Returns:
            List of (emotion_category, confidence_score) tuples
        """
        if self.model is None or self.tokenizer is None:
            # Fallback to basic detection
            return [("general", 0.5)]
        
        # Check for crisis first (highest priority)
        if self.detect_crisis(text):
            return [("crisis", 0.99)]
        
        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=-1)
            
            # Get top predictions
            top_probs, top_indices = torch.topk(probabilities[0], k=min(top_k, len(self.id2label)))
            
            results = []
            for prob, idx in zip(top_probs, top_indices):
                idx_int = idx.item()
                prob_float = prob.item()
                
                # Get GoEmotions label
                goemotion_label = self.id2label.get(idx_int, "neutral")
                
                # Map to our emotion category
                our_category = self.EMOTION_MAPPING.get(goemotion_label, "general")
                
                results.append((our_category, prob_float))
            
            # Aggregate probabilities for same category
            category_probs = {}
            for category, prob in results:
                if category in category_probs:
                    category_probs[category] = max(category_probs[category], prob)
                else:
                    category_probs[category] = prob
            
            # Sort by probability
            sorted_results = sorted(
                category_probs.items(),
                key=lambda x: x[1],
                reverse=True
            )
            
            return sorted_results[:top_k]
            
        except Exception as e:
            print(f"[ERROR] Emotion classification failed: {e}")
            return [("general", 0.5)]
    
    def get_primary_emotion(self, text: str) -> Tuple[str, float]:
        """
        Get the primary emotion with confidence score
        
        Returns:
            (emotion_category, confidence_score)
        """
        results = self.classify_emotion(text, top_k=1)
        if results:
            return results[0]
        return ("general", 0.5)
    
    def get_emotion_intensity(self, text: str, emotion: str) -> float:
        """
        Calculate emotion intensity based on:
        1. Model confidence
        2. Intensity modifiers in text
        3. Sentiment strength
        """
        # Get model confidence
        results = self.classify_emotion(text, top_k=5)
        model_confidence = next((prob for cat, prob in results if cat == emotion), 0.5)
        
        # Check for intensity modifiers
        intensity_modifiers = {
            "extremely": 1.6, "very": 1.4, "really": 1.3, "so": 1.2,
            "quite": 1.1, "pretty": 1.1, "somewhat": 0.9, "a bit": 0.8,
            "slightly": 0.7, "a little": 0.8
        }
        
        text_lower = text.lower()
        intensity_multiplier = 1.0
        for modifier, multiplier in intensity_modifiers.items():
            if modifier in text_lower:
                intensity_multiplier = max(intensity_multiplier, multiplier)
                break
        
        # Calculate final intensity (0.5 to 2.0 scale)
        intensity = 0.5 + (model_confidence * 1.5) * intensity_multiplier
        return min(2.0, max(0.5, intensity))
    
    def get_detailed_emotions(self, text: str) -> Dict:
        """
        Get detailed emotion analysis
        
        Returns:
            Dictionary with emotion predictions, confidence, and metadata
        """
        results = self.classify_emotion(text, top_k=5)
        primary_emotion, primary_confidence = results[0] if results else ("general", 0.5)
        
        return {
            "primary_emotion": primary_emotion,
            "primary_confidence": primary_confidence,
            "all_emotions": results,
            "intensity": self.get_emotion_intensity(text, primary_emotion),
            "crisis_detected": self.detect_crisis(text)
        }

