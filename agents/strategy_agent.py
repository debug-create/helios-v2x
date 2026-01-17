import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class HeliosCopilot:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None

    def get_voice_command(self, speed, sun, grad, power):
        """
        Generates a short, tactical command using Groq Llama 3.
        """
        if not self.client:
            return "⚠️ AI OFFLINE: ADD GROQ API KEY"

        # Context: The car is part of a V2X swarm
        system_prompt = (
            "You are HELIOS, an advanced AI Operating System for a Solar EV Swarm. "
            "Your job is to optimize energy. Speak like a cyberpunk tactical interface (JARVIS meets Cyberpunk 2077). "
            "Be extremely concise (max 15 words)."
        )

        user_prompt = f"""
        TELEMETRY REPORT:
        - Speed: {speed} km/h
        - Solar Input: {sun} W/m²
        - Road Gradient: {grad}%
        - Net Power Draw: {int(power)} W
        
        SITUATION:
        We just executed a V2X Smart Contract to buy power from a neighbor because our battery is critical.
        
        TASK:
        Give the driver a 1-sentence status update and a speed recommendation.
        """

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model="llama3-8b-8192", # Very fast, free tier
                temperature=0.7,
                max_tokens=60,
            )
            return chat_completion.choices[0].message.content.strip()
        except Exception as e:
            return f"⚠️ NETWORK ERROR: {str(e)}"