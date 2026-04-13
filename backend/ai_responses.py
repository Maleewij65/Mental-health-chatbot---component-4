"""
AI-powered casual conversation responses using the Groq OpenAI-compatible API
"""
import os
from typing import Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class AIResponseGenerator:
    """Generate casual conversation responses using the Groq OpenAI-compatible API"""

    def __init__(self):
        self.api_key = os.getenv('GROQ_API_KEY')
        self.model = os.getenv('GROQ_MODEL', 'openai/gpt-oss-20b')
        self.client = None

        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url='https://api.groq.com/openai/v1')
            print('[OK] Groq API configured successfully')
        else:
            print('[WARNING] Groq API key not found in .env')

    def generate_casual_response(self, message: str) -> Optional[str]:
        """
        Generate a casual conversation response using Groq.

        Args:
            message: User's message

        Returns:
            AI-generated response or a fallback message if the call fails
        """
        if not self.client:
            print('[WARNING] Groq API client not initialized')
            return "I'm sorry, I'm not able to respond right now. Please try again later."

        try:
            print(f'[DEBUG] Calling Groq chat completion model {self.model}')
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a friendly, casual conversation partner.'},
                    {'role': 'user', 'content': message}
                ],
                max_tokens=150,
                temperature=0.7,
                n=1,
            )

            choices = getattr(response, 'choices', None)
            if not choices:
                raise ValueError('No choices returned from Groq chat completion')

            ai_response = choices[0].message.content.strip()
            if not ai_response:
                raise ValueError('Unable to parse chat completion response text')

            safe_preview = ai_response[:50].encode('utf-8', errors='replace').decode('utf-8')
            print(f"[OK] Groq response received successfully: {safe_preview}...")
            return ai_response

        except Exception as e:
            print(f'[ERROR] AI API call failed: {type(e).__name__}')
            print(f'[ERROR] Error message: {str(e)}')
            return "I'm having trouble connecting right now. Let's chat about something else!"
