from .base_agent import BaseAgent
from .prompts import REQUIREMENT_PROMPT


class RequirementAgent(BaseAgent):

    def run(self, project):
        prompt = REQUIREMENT_PROMPT + project
        return self.generate(prompt)