from .base_agent import BaseAgent
from .prompts import DESIGN_PROMPT


class DesignAgent(BaseAgent):

    def run(self, project):
        prompt = DESIGN_PROMPT + project
        return self.generate(prompt)