from .base_agent import BaseAgent
from .prompts import TESTING_PROMPT


class TestingAgent(BaseAgent):

    def run(self, project):
        prompt = TESTING_PROMPT + project
        return self.generate(prompt)
