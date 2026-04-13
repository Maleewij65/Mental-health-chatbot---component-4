"""
Test script for DistilBERT emotion classifier
"""
from bert_emotion_classifier import DistilBERTEmotionClassifier

def test_classifier():
    print("=" * 60)
    print("Testing DistilBERT Emotion Classifier")
    print("=" * 60)
    print()
    
    # Initialize classifier
    print("[INFO] Initializing classifier...")
    classifier = DistilBERTEmotionClassifier()
    
    if classifier.model is None:
        print("[ERROR] Failed to load model. Check installation.")
        return
    
    print("[OK] Classifier ready!")
    print()
    
    # Test cases
    test_messages = [
        ("I'm extremely anxious about my presentation tomorrow", "express_anxiety"),
        ("I feel so sad and hopeless right now", "express_depression"),
        ("Work is stressing me out completely", "express_stress"),
        ("I'm feeling much better today!", "feeling_better"),
        ("I'm so grateful for your help", "feeling_better"),
        ("I feel lonely and isolated", "express_loneliness"),
        ("I'm really scared about what might happen", "express_anxiety"),
        ("Everything feels meaningless", "express_depression"),
    ]
    
    print("Testing emotion detection:")
    print("-" * 60)
    
    correct = 0
    total = len(test_messages)
    
    for message, expected in test_messages:
        emotion, confidence = classifier.get_primary_emotion(message)
        match = "✓" if emotion == expected else "✗"
        if emotion == expected:
            correct += 1
        
        print(f"{match} '{message[:50]}...'")
        print(f"  → Detected: {emotion} ({confidence:.2f}) | Expected: {expected}")
        print()
    
    print("-" * 60)
    print(f"Accuracy: {correct}/{total} ({correct/total*100:.1f}%)")
    print()
    
    # Test detailed analysis
    print("Detailed emotion analysis example:")
    print("-" * 60)
    test_msg = "I'm really anxious and scared about my exam"
    details = classifier.get_detailed_emotions(test_msg)
    print(f"Message: '{test_msg}'")
    print(f"Primary Emotion: {details['primary_emotion']}")
    print(f"Confidence: {details['primary_confidence']:.2f}")
    print(f"Intensity: {details['intensity']:.2f}")
    print(f"Top Emotions: {details['all_emotions'][:3]}")
    print()
    
    print("=" * 60)
    print("[OK] Testing complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_classifier()


