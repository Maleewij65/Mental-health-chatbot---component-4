import random

CBT_RESPONSES = {
    "express_anxiety": [
        "I hear that you're feeling anxious. That must be really difficult. Let's take a moment together - can you try taking three slow, deep breaths with me? Inhale for 4 counts, hold for 4, exhale for 4.",
        
        "Anxiety can feel overwhelming, and I want you to know that what you're feeling is valid. Let's ground ourselves. Can you name 5 things you can see around you right now?",
        
        "Thank you for sharing that you're feeling anxious. When anxiety rises, our thoughts can spiral. What's one specific worry we can talk through together?",
        
        "I understand you're experiencing anxiety. Let's try a grounding technique: Notice 5 things you can see, 4 things you can touch, 3 things you can hear, 2 things you can smell, and 1 thing you can taste.",
        
        "Anxiety is your body's alarm system, and right now it's trying to protect you. But let's check - is there actual danger, or is your mind anticipating something? Sometimes recognizing this helps us calm down."
    ],
    
    "express_depression": [
        "I hear you're feeling sad, and I want you to know that your feelings are valid. Depression can make everything feel heavy. Can you tell me one small thing that brought you even a tiny bit of comfort today?",
        
        "Thank you for trusting me with how you're feeling. When we're depressed, it's hard to see past the darkness. Let's start small - what's one very tiny thing you could do for yourself today, even if it feels impossible?",
        
        "I understand you're going through a difficult time. Depression can make it feel like nothing will get better, but please know that feelings do shift over time. What has helped you feel even slightly better in the past?",
        
        "Your feelings are completely valid. Depression can make us feel disconnected from everything. Is there someone in your life you feel comfortable reaching out to, or would you like to talk more about what you're experiencing?",
        
        "Sometimes when we're depressed, even basic tasks feel impossible. That's okay. You don't have to do everything - just one small thing is enough. What's one tiny step you could take today?"
    ],
    
    "express_stress": [
        "It sounds like you're carrying a lot right now. Stress can feel overwhelming. Let's break this down - what's the one thing causing you the most stress right now?",
        
        "I hear that you're stressed. That's a natural response when we feel overwhelmed. Let's try something: take a deep breath, and then tell me - what's one thing you could do in the next hour that might help relieve some of that pressure?",
        
        "Stress can make everything feel urgent and impossible. Let's pause for a moment. Can you identify which stressors are in your control and which aren't? Sometimes recognizing this can help us focus our energy.",
        
        "Thank you for sharing. When we're stressed, our bodies tense up. Try this: tense your shoulders up to your ears for 5 seconds, then release. How does that feel?",
        
        "Being stressed is exhausting. Let's prioritize together - if you could only tackle one thing today, what would be most helpful? Sometimes focusing on just one task can reduce the overwhelm."
    ],
    
    "express_loneliness": [
        "I hear that you're feeling lonely. That can be one of the hardest feelings to sit with. Please know that you're not alone in feeling this way, and I'm here with you right now. What do you miss most about connection?",
        
        "Loneliness can be so painful. Thank you for sharing this with me. Even though I'm not human, I want you to know that this connection matters. What would feeling less lonely look like for you?",
        
        "I understand you're feeling isolated. Loneliness can happen even when we're surrounded by people. Is there someone from your past or present you might feel comfortable reaching out to, even with a simple hello?",
        
        "Feeling lonely is incredibly difficult. It's brave of you to acknowledge it. Sometimes small connections can help - is there a community activity, online group, or place where you might feel comfortable being around others?",
        
        "Loneliness tells us that connection is important to us, which is actually a strength. What kind of connection are you craving - do you need deep conversation, or would just being around people help?"
    ],
    
    "feeling_better": [
        "I'm so glad to hear that! It's wonderful that you're feeling better. What do you think helped you reach this point?",
        
        "That's fantastic! Recognizing when we feel better is important. What positive change did you notice in yourself?",
        
        "I'm really happy to hear that you're feeling better. This is progress! How would you describe what's different now?",
        
        "That's great news! Feeling better is a sign that you're taking care of yourself. What are you going to do to maintain this positive feeling?",
        
        "This is wonderful to hear! You've made progress, and that's something to celebrate. What worked well for you that you might use again in the future?"
    ],
    
    "greet": [
        "Hello! 🌟 Welcome. I'm here to support you with evidence-based CBT techniques. How are you feeling today?",
        
        "Hi there! It's good to see you. I'm here to listen and help. What's on your mind today?",
        
        "Welcome! 💙 I'm glad you're here. Take your time and share whatever feels right. How are you doing?",
        
        "Hello! Thank you for reaching out. This is a safe space. How can I support you today?",
        
        "Hi! 🌈 It's great that you're here. Whether you're having a good day or a tough one, I'm here to listen. What would you like to talk about?"
    ],
    
    "general": [
        "I'm here to listen. Can you tell me more about what's on your mind?",
        
        "Thank you for sharing that with me. How are you feeling about this?",
        
        "I appreciate you opening up. What would be most helpful for you right now?",
        
        "I'm listening. Is there something specific that's concerning you?",
        
        "That sounds important. Would you like to explore this further together?"
    ]
}

CRISIS_RESPONSE = """I'm very concerned about what you've shared. Please know that you matter and your life is valuable.

🚨 IMMEDIATE HELP AVAILABLE 24/7:

🌍 International:
- findahelpline.com

If you're in immediate danger, please call emergency services (911 in US, 999 in UK) or go to your nearest emergency room.

These trained counselors are available right now and want to help. Please reach out - you don't have to face this alone.

I care about your wellbeing, but I'm not equipped to handle crisis situations. Professional help is essential right now. 💙"""

def get_cbt_response(intent, message=""):
    """Get appropriate CBT response based on intent"""
    # Check for crisis keywords
    crisis_keywords = [
        "suicide", "kill myself", "want to die", "end my life", 
        "self-harm", "hurt myself", "better off dead", "can't go on"
    ]
    if any(keyword in message.lower() for keyword in crisis_keywords):
        return CRISIS_RESPONSE, "Crisis Intervention"
    
    # Get responses for intent
    responses = CBT_RESPONSES.get(intent, CBT_RESPONSES["general"])
    response = random.choice(responses)
    
    # Determine CBT technique
    technique_mapping = {
        "express_anxiety": "Cognitive Restructuring & Grounding",
        "express_depression": "Behavioral Activation & Validation",
        "express_stress": "Problem-Solving & Relaxation",
        "express_loneliness": "Connection Building & Validation",
        "feeling_better": "Progress Reinforcement",
        "greet": "Engagement & Rapport Building",
        "general": "Active Listening & Reflection"
    }
    
    technique = technique_mapping.get(intent, "Supportive Counseling")
    
    return response, technique