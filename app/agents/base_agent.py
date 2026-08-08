import os
from abc import ABC, abstractmethod

from dotenv import load_dotenv
from google import genai


load_dotenv()


class BaseAgent(ABC):

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found!")

        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str) -> str:
        """
        Generate a response using Gemini.
        """

        response = self.client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt,
        )

        return response.text

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Unique name of the agent.
        """
        pass

    @property
    @abstractmethod
    def capabilities(self) -> list[str]:
        """
        Capabilities supported by this agent.
        """
        pass

    @abstractmethod
    def execute(self, task: str) -> dict:
        """
        Execute the task and return a JSON-compatible result.
        """
        pass
