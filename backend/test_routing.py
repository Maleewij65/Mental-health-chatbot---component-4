"""Test the new routing logic with emotional keyword and tip request detection"""
from nlp_processor import NLPEmotionDetector
from main import contains_any_emotional_keywords

detector = NLPEmotionDetector()

# Test cases
test_cases = [
    'Hello',
    'I have an exam tomorrow',
    'I feel very anxious about the exam',
    'I am stressed',
    'How are you doing today?',
    'I feel depressed',
    'I am feeling lonely',
    'But I am a bit stressed right now',
    'Can you suggest some tips to be calm in the exam',
    'I wanted to relax a bit, so I went for a walk',
    'I am happy',
]

print("=" * 90)
print("ROUTING TEST - Emotional Keywords & Tip Request Detection")
print("=" * 90)

for message in test_cases:
    detected_intent, conf = detector.get_primary_emotion(message)
    has_emotions = contains_any_emotional_keywords(message)
    is_tip_req = detector.is_tip_request(message)
    
    # Match actual routing logic
    if is_tip_req or has_emotions:
        route = "CBT"
    else:
        route = "AI"
    
    print(f'\nMessage: "{message}"')
    print(f'  → Detected Intent: {detected_intent}')
    print(f'  → Has Emotional Keywords: {has_emotions}')
    print(f'  → Is Tip Request: {is_tip_req}')
    print(f'  → ROUTE: {route}')

print("\n" + "=" * 90)

