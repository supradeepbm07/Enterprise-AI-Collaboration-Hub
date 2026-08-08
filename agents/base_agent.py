import os
from google import genai


class BaseAgent:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found!")

        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt):
        response = self.client.models.generate_content(
           model="gemini-3.5-flash",
            contents=prompt,
        )

        return response.text
