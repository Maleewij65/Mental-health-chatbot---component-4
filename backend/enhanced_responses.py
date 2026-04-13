"""
Enhanced context-aware response generation with personalization
"""
import random
from typing import Dict, List, Optional, Tuple
from nlp_processor import NLPEmotionDetector
from conversation_memory import ConversationMemory
from personalized_tips import PersonalizedTipsGenerator
from adaptive_communication import AdaptiveCommunication

class EnhancedResponseGenerator:
    """Generate personalized, context-aware CBT responses"""
    
    def __init__(self):
        self.nlp = NLPEmotionDetector()
        self.memory = ConversationMemory()
        self.tips_generator = PersonalizedTipsGenerator()
        self.communication_adapter = AdaptiveCommunication()
        self.response_history = {}  # Track recent responses per user to avoid repetition
        
        # Enhanced response templates with placeholders for personalization
        self.response_templates = {
            "express_anxiety": {
                "high_intensity": [
                    "I can hear how overwhelming this anxiety feels for you right now. Your body is in fight-or-flight mode, and that's completely understandable. Let's slow things down together. Can you try this with me: breathe in slowly for 4 counts, hold for 4, and breathe out for 6 counts. We'll do this three times together.",
                    
                    "Anxiety can make everything feel urgent and dangerous, even when we're safe. I want you to know that what you're experiencing is real, and it's also something we can work through. Right now, can you name one thing you can see, one thing you can touch, and one thing you can hear? This helps ground us in the present moment.",
                    
                    "Thank you for sharing this with me. When anxiety spikes, our thoughts can race and spiral. Let's pause for a moment. What's the specific worry that's bothering you most right now? Sometimes naming it out loud can help us see it more clearly."
                ],
                "medium_intensity": [
                    "I understand you're feeling anxious. That's a difficult feeling to sit with. What's one thing that's contributing to this anxiety right now?",
                    
                    "Anxiety can be really uncomfortable. Let's take a moment to check in - is there something specific triggering this, or is it more of a general feeling?",
                    
                    "I hear you're feeling anxious. Sometimes anxiety is our body's way of trying to protect us. Can you try taking a few deep breaths and see if that helps even a little?"
                ],
                "low_intensity": [
                    "I notice you mentioned feeling a bit anxious. That's okay - anxiety is a normal human emotion. What would be helpful for you right now?",
                    
                    "It sounds like you're experiencing some anxiety. Would you like to talk about what's on your mind, or would a quick grounding exercise be more helpful?"
                ]
            },
            
            "express_depression": {
                "high_intensity": [
                    "I hear how heavy this feels for you right now. Depression can make everything seem dark and hopeless, and I want you to know that your feelings are completely valid. You're not alone in this, even though it might feel that way. Can you tell me one tiny thing - even if it seems insignificant - that you've done today? Sometimes recognizing small actions helps us see our strength.",
                    
                    "Thank you for trusting me with how you're feeling. When depression is intense, even getting through the day can feel impossible. That's okay. You don't have to do everything - just being here and talking is enough. What's one very small thing that might feel manageable right now, even if it's just staying in this conversation?",
                    
                    "I understand you're going through a really difficult time. Depression can make it feel like nothing will ever get better, but please know that feelings do shift and change over time, even when it doesn't feel like it. What has helped you feel even slightly better in the past, even if it was just for a moment?"
                ],
                "medium_intensity": [
                    "I hear you're feeling down, and that's really hard. Depression can make everything feel heavy. Is there one small thing you could do for yourself today, even if it feels difficult?",
                    
                    "Thank you for sharing how you're feeling. When we're depressed, it's hard to see past the darkness. Can you think of one thing that's brought you even a tiny bit of comfort recently?",
                    
                    "I understand you're going through a tough time. Your feelings are valid. Is there someone in your life you feel comfortable reaching out to, or would you like to talk more about what you're experiencing?"
                ],
                "low_intensity": [
                    "I notice you're feeling a bit down. That's okay - we all have difficult days. What would be most helpful for you right now?",
                    
                    "It sounds like you're experiencing some sadness. Would you like to talk about what's contributing to this, or would you prefer some gentle support?"
                ]
            },
            
            "express_stress": {
                "high_intensity": [
                    "It sounds like you're carrying a tremendous amount right now. Stress can feel completely overwhelming when everything piles up. Let's pause for a moment and break this down together. What's the one thing causing you the most stress right now? Sometimes identifying the biggest stressor helps us tackle it step by step.",
                    
                    "I hear how stressed you're feeling. When we're overwhelmed, our bodies and minds can feel like they're in overdrive. Let's try something: take a deep breath in, hold it for a moment, and then breathe out slowly. Now, can you identify which stressors are actually in your control right now, and which ones aren't? Sometimes this distinction helps us focus our energy where it can make a difference.",
                    
                    "Thank you for sharing this with me. Stress can make everything feel urgent and impossible. When we're stressed, our bodies tense up. Try this: tense your shoulders up to your ears for 5 seconds, then release completely. How does that feel? Sometimes physical relaxation can help our minds settle too."
                ],
                "medium_intensity": [
                    "I understand you're feeling stressed. That's a natural response when we have a lot on our plates. What's one thing you could do in the next hour that might help relieve some of that pressure?",
                    
                    "Stress can be really exhausting. Let's prioritize together - if you could only tackle one thing today, what would be most helpful? Sometimes focusing on just one task can reduce the overwhelm.",
                    
                    "I hear you're stressed. That's completely understandable. Can you identify what's contributing most to this stress right now?"
                ],
                "low_intensity": [
                    "I notice you mentioned feeling stressed. That's a common experience. What would be most helpful for you right now?",
                    
                    "It sounds like you're dealing with some stress. Would you like to talk about what's on your plate, or would some stress-management tips be more helpful?"
                ]
            },
            
            "express_loneliness": {
                "high_intensity": [
                    "I hear how deeply lonely you're feeling right now. Loneliness can be one of the most painful human experiences, and I want you to know that you're not alone in feeling this way. Even though I'm not human, I'm here with you right now, and this connection matters. What do you miss most about connection? Sometimes naming what we need helps us find ways to meet that need.",
                    
                    "Thank you for sharing this with me. Loneliness can be incredibly difficult, especially when it feels like no one understands or cares. Please know that your feelings are completely valid. What would feeling less lonely look like for you? Sometimes envisioning what connection would feel like can be a first step toward finding it.",
                    
                    "I understand you're feeling isolated and alone. Loneliness can happen even when we're surrounded by people, which can make it feel even more confusing. Is there someone from your past or present - even someone you haven't talked to in a while - that you might feel comfortable reaching out to, even with just a simple hello?"
                ],
                "medium_intensity": [
                    "I hear you're feeling lonely. That can be really difficult. Loneliness tells us that connection is important to us, which is actually a strength. What kind of connection are you craving right now - deep conversation, or would just being around people help?",
                    
                    "Thank you for sharing this. Feeling lonely is hard. Sometimes small connections can help - is there a community activity, online group, or place where you might feel comfortable being around others?",
                    
                    "I understand you're feeling isolated. Loneliness can happen even when we're not physically alone. What would help you feel more connected right now?"
                ],
                "low_intensity": [
                    "I notice you mentioned feeling a bit lonely. That's a valid feeling. What would help you feel more connected?",
                    
                    "It sounds like you're experiencing some loneliness. Would you like to talk about what connection means to you, or explore ways to build more connections?"
                ]
            },
            
            "feeling_better": {
                "high_intensity": [
                    "I'm so genuinely happy to hear that you're feeling better! That's wonderful progress, and I'm really glad for you. What do you think helped you reach this point? Understanding what works for us can help us use those strategies again in the future.",
                    
                    "That's fantastic news! Recognizing when we feel better is such an important skill. What positive changes have you noticed in yourself? Sometimes acknowledging our progress helps us build on it.",
                    
                    "I'm really happy to hear this! Feeling better is a sign that you're taking care of yourself, and that's something to celebrate. What are you going to do to maintain this positive feeling? Building on what's working can help us sustain progress."
                ],
                "medium_intensity": [
                    "That's great to hear! I'm glad you're feeling better. What do you think contributed to this improvement?",
                    
                    "Wonderful! It's good to know you're doing better. What positive change did you notice?",
                    
                    "I'm happy to hear that! What worked well for you that you might use again?"
                ],
                "low_intensity": [
                    "That's nice to hear! I'm glad things are feeling a bit better. What's been helpful?",
                    
                    "Good to know you're feeling better! Keep up whatever's working for you."
                ]
            },
            
            "greet": [
                "Hello! I'm here to support you with evidence-based CBT techniques. How are you feeling today?",
                
                "Hi there! It's good to see you. I'm here to listen and help. What's on your mind today?",
                
                "Welcome! I'm glad you're here. Take your time and share whatever feels right. How are you doing?",
                
                "Hello! Thank you for reaching out. This is a safe space. How can I support you today?",
                
                "Hi! It's great that you're here. Whether you're having a good day or a tough one, I'm here to listen. What would you like to talk about?"
            ],
            
            "general": [
                "I'm here to listen. Can you tell me more about what's on your mind?",
                
                "Thank you for sharing that with me. How are you feeling about this?",
                
                "I appreciate you opening up. What would be most helpful for you right now?",
                
                "I'm listening. Is there something specific that's concerning you?",
                
                "That sounds important. Would you like to explore this further together?"
            ]
        }
        
        self.crisis_response = """I'm very concerned about what you've shared. Please know that you matter and your life is valuable.

🚨 IMMEDIATE HELP AVAILABLE 24/7:

🌍 International:
- findahelpline.com

If you're in immediate danger, please call emergency services (911 in US, 999 in UK) or go to your nearest emergency room.

These trained counselors are available right now and want to help. Please reach out - you don't have to face this alone.

I care about your wellbeing, but I'm not equipped to handle crisis situations. Professional help is essential right now. 💙"""
    
    def get_intensity_level(self, intensity: float) -> str:
        """Determine intensity level from score"""
        if intensity >= 1.5:
            return "high_intensity"
        elif intensity >= 1.2:
            return "medium_intensity"
        else:
            return "low_intensity"
    
    def personalize_response(self, response: str, key_phrases: List[str], 
                            previous_intent: Optional[str] = None,
                            conversation_context: List[Dict] = None,
                            user_message: str = "") -> str:
        """Add personalization to response based on user's specific words and context"""
        personalized = response
        
        # Acknowledge specific things mentioned
        if key_phrases:
            # Extract the most relevant phrase
            main_phrase = key_phrases[0] if key_phrases else ""
            if main_phrase and len(main_phrase) < 50:  # Reasonable length
                # Add acknowledgment at the beginning
                acknowledgments = [
                    f"I hear you mentioning {main_phrase}.",
                    f"Regarding {main_phrase}, I understand.",
                    f"About {main_phrase} - that makes sense."
                ]
                if random.random() < 0.3:  # 30% chance to add acknowledgment
                    personalized = random.choice(acknowledgments) + " " + personalized
        
        # Reference previous conversation
        if conversation_context and len(conversation_context) > 1:
            prev_exchange = conversation_context[-2]  # Second to last
            prev_emotion = prev_exchange.get('intent', '')
            prev_message = prev_exchange.get('user_message', '')
            
            # If continuing same topic
            if previous_intent == prev_emotion and previous_intent not in ['greet', 'general']:
                continuations = [
                    "Continuing from where we left off,",
                    "Building on what you shared earlier,",
                    "I remember you mentioned feeling this way before.",
                ]
                if random.random() < 0.4:  # 40% chance
                    personalized = random.choice(continuations) + " " + personalized
        
        # Add emotional validation
        if user_message:
            validation_phrases = [
                "I can see why that would be difficult.",
                "That sounds really challenging.",
                "I understand how that could feel overwhelming.",
                "Your feelings are completely valid.",
            ]
            if random.random() < 0.3:  # 30% chance
                personalized = personalized + " " + random.choice(validation_phrases)
        
        return personalized
    
    def generate_response(self, intent: str, message: str, 
                         intensity: float = 1.0,
                         previous_intent: Optional[str] = None,
                         user_id: Optional[str] = None,
                         mood_score: int = 5,
                         conversation_context: Optional[List[Dict]] = None) -> Tuple[str, str]:
        """
        Generate context-aware, personalized response with memory and adaptation
        Returns: (response_text, cbt_technique)
        """
        # Check for crisis first
        if intent == "crisis":
            return self.crisis_response, "Crisis Intervention"
        
        # Get conversation context if not provided
        if conversation_context is None and user_id:
            conversation_context = self.memory.get_recent_context(user_id, 5)
        
        # Get emotional pattern
        emotional_pattern = {}
        if user_id:
            conv_summary = self.memory.get_conversation_summary(user_id)
            emotional_pattern = conv_summary.get('emotional_pattern', {})
        
        # Get key phrases from user message
        key_phrases = self.nlp.extract_key_phrases(message)
        
        # Check if user is asking for tips/suggestions - ALWAYS provide tips when explicitly asked
        is_tip_request = self.nlp.is_tip_request(message)
        
        # Handle tip requests first (before other intents)
        if is_tip_request:
            tip_topic = self.nlp.extract_tip_topic(message, intent)
            
            # Map topic to intent for tip selection
            topic_to_intent = {
                "anxiety": "express_anxiety",
                "depression": "express_depression",
                "stress": "express_stress",
                "loneliness": "express_loneliness",
            }
            
            tip_intent = topic_to_intent.get(tip_topic, intent)
            
            # Get multiple tips for the user
            tips = []
            if user_id:
                try:
                    # Get 2-3 different tips
                    for _ in range(3):
                        tip = self.tips_generator.get_personalized_tip(
                            user_id, tip_intent, conversation_context or []
                        )
                        if tip and tip not in tips:
                            tips.append(tip)
                        if len(tips) >= 2:
                            break
                except Exception as e:
                    print(f"[WARNING] Error getting tips: {e}")
            
            # If no tips from generator, use fallback tips
            if not tips:
                tips = self._get_fallback_tips(tip_intent)
            
            # Build response with tips
            response = self._build_tip_response(tips, tip_topic, message)
            technique = "Practical Tips & Techniques"
            
            # Track response to avoid repetition
            if user_id:
                self._track_response(user_id, response)
            
            return response, technique
        
        # Handle greetings
        if intent == "greet":
            response = self._select_non_repetitive_response(
                self.response_templates["greet"], user_id
            )
            return response, "Engagement & Rapport Building"
        
        # Handle general responses
        if intent == "general":
            response = self._select_non_repetitive_response(
                self.response_templates["general"], user_id
            )
            return response, "Active Listening & Reflection"
        
        # Get intensity-based response for emotional intents
        if intent in self.response_templates:
            intensity_level = self.get_intensity_level(intensity)
            
            # Get appropriate response templates
            if isinstance(self.response_templates[intent], dict):
                templates = self.response_templates[intent].get(
                    intensity_level,
                    self.response_templates[intent].get("medium_intensity", [])
                )
            else:
                templates = self.response_templates[intent]
            
            if templates:
                # Select non-repetitive response
                response = self._select_non_repetitive_response(templates, user_id)
            else:
                # Fallback
                response = self._select_non_repetitive_response(
                    self.response_templates.get("general", ["I'm here to listen."]), 
                    user_id
                )
        else:
            response = self._select_non_repetitive_response(
                self.response_templates["general"], user_id
            )
        
        # Get personalized tip if appropriate (with error handling)
        tip = None
        try:
            if user_id and intent in ["express_anxiety", "express_depression", 
                                      "express_stress", "express_loneliness"]:
                tip = self.tips_generator.get_personalized_tip(
                    user_id, intent, conversation_context or []
                )
        except Exception as e:
            print(f"[WARNING] Error generating personalized tip: {e}")
            tip = None  # Continue without tip if it fails
        
        # Select communication style (with error handling)
        try:
            emotional_pattern = {}
            if conversation_context:
                from conversation_memory import ConversationMemory
                memory = ConversationMemory()
                conv_summary = memory.get_conversation_summary(user_id) if user_id else {}
                emotional_pattern = conv_summary.get('emotional_pattern', {})
        except Exception:
            emotional_pattern = {}
        
        comm_style = self.communication_adapter.select_communication_style(
            intent, intensity, mood_score, emotional_pattern
        )
        
        # Personalize response with context
        response = self.personalize_response(
            response, key_phrases, previous_intent, 
            conversation_context, message
        )
        
        # Add tip if available (50% chance to include naturally, unless explicitly requested)
        if tip and not is_tip_request and random.random() < 0.5:
            tip_intros = [
                "Here's something that might help:",
                "You might find this useful:",
                "Consider trying this:",
            ]
            response = response + " " + random.choice(tip_intros) + " " + tip
        
        # Adapt communication style
        response = self.communication_adapter.adapt_phrasing(response, comm_style)
        
        # Add natural follow-up questions (40% chance)
        if random.random() < 0.4 and intent not in ["greet", "feeling_better"]:
            follow_ups = self._generate_follow_up_question(intent, intensity, emotional_pattern)
            if follow_ups:
                response = response + " " + random.choice(follow_ups)
        
        # Determine CBT technique
        technique_mapping = {
            "express_anxiety": "Cognitive Restructuring & Grounding Techniques",
            "express_depression": "Behavioral Activation & Validation",
            "express_stress": "Problem-Solving & Relaxation Techniques",
            "express_loneliness": "Connection Building & Social Support",
            "feeling_better": "Progress Reinforcement & Positive Psychology",
            "greet": "Engagement & Rapport Building",
            "general": "Active Listening & Reflection"
        }
        
        technique = technique_mapping.get(intent, "Supportive Counseling")
        
        # Track response to avoid repetition
        if user_id:
            self._track_response(user_id, response)
        
        return response, technique
    
    def _select_non_repetitive_response(self, templates: List[str], 
                                       user_id: Optional[str] = None) -> str:
        """Select a response that hasn't been used recently"""
        if not user_id or user_id not in self.response_history:
            return random.choice(templates)
        
        recent_responses = self.response_history[user_id]
        
        # Filter out recently used responses
        available = [t for t in templates if t not in recent_responses[-5:]]
        
        if not available:
            available = templates  # Use all if all were used
        
        selected = random.choice(available)
        return selected
    
    def _track_response(self, user_id: str, response: str):
        """Track responses to avoid repetition"""
        if user_id not in self.response_history:
            self.response_history[user_id] = []
        
        self.response_history[user_id].append(response)
        
        # Keep only last 10 responses
        if len(self.response_history[user_id]) > 10:
            self.response_history[user_id] = self.response_history[user_id][-10:]
    
    def _generate_follow_up_question(self, intent: str, intensity: float, 
                                     emotional_pattern: Dict) -> List[str]:
        """Generate natural follow-up questions"""
        follow_ups = {
            "express_anxiety": [
                "What's one thing that might help you feel a bit calmer right now?",
                "Can you identify what's triggering this anxiety?",
                "What would make you feel safer in this moment?",
            ],
            "express_depression": [
                "What's one tiny thing that might feel manageable today?",
                "Is there something that's brought you even a moment of comfort recently?",
                "What would feeling a bit better look like for you?",
            ],
            "express_stress": [
                "What's the one thing causing you the most stress right now?",
                "What would help you feel less overwhelmed?",
                "Can you identify which stressors are in your control?",
            ],
            "express_loneliness": [
                "What kind of connection are you craving right now?",
                "Is there someone you've been meaning to reach out to?",
                "What would feeling more connected look like for you?",
            ],
        }
        
        # Add pattern-aware questions
        if emotional_pattern.get('improving', False):
            follow_ups.get(intent, []).extend([
                "What do you think has been helping you feel better?",
                "How can we build on this progress?",
            ])
        
        return follow_ups.get(intent, [])
    
    def _build_tip_response(self, tips: List[str], topic: str, user_message: str) -> str:
        """Build a response when user explicitly asks for tips"""
        if not tips:
            return "I'd be happy to help! Could you tell me a bit more about what you're struggling with? That way I can give you more specific tips."
        
        # Build response with tips
        response_parts = []
        
        # Opening
        openings = [
            "Absolutely! Here are some tips that might help:",
            "I'd be happy to share some helpful techniques:",
            "Here are some strategies you can try:",
            "Let me suggest some things that might help:",
        ]
        response_parts.append(random.choice(openings))
        
        # Add tips
        for i, tip in enumerate(tips[:3], 1):  # Max 3 tips
            response_parts.append(f"\n\n{i}. {tip}")
        
        # Closing
        closings = [
            "\n\nTry starting with one that feels most manageable for you right now.",
            "\n\nPick the one that resonates most with you and give it a try.",
            "\n\nRemember, you don't have to try them all at once - start with what feels doable.",
        ]
        response_parts.append(random.choice(closings))
        
        return "".join(response_parts)
    
    def _get_fallback_tips(self, intent: str) -> List[str]:
        """Get fallback tips if personalized tips fail"""
        fallback_tips = {
            "express_anxiety": [
                "Try the 4-7-8 breathing technique: inhale for 4 counts, hold for 7, exhale for 8. This activates your body's relaxation response.",
                "Use the 5-4-3-2-1 grounding technique: Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste.",
            ],
            "express_depression": [
                "Start with micro-goals: one tiny action today, even if it's just getting out of bed or drinking water.",
                "Create a 'done list' instead of a to-do list - write down what you've accomplished, no matter how small.",
            ],
            "express_stress": [
                "Use the Eisenhower Matrix: categorize tasks as urgent/important, important/not urgent, urgent/not important, or neither.",
                "Take regular breaks using the Pomodoro Technique: 25 minutes work, 5 minutes rest.",
            ],
            "express_loneliness": [
                "Reach out to someone you haven't talked to in a while - even a simple 'thinking of you' message helps.",
                "Join a community group or online forum related to your interests - shared interests create natural connections.",
            ],
        }
        
        return fallback_tips.get(intent, [
            "Practice deep breathing: take slow, deep breaths to help calm your mind.",
            "Try journaling: write down your thoughts and feelings to help process them.",
        ])


