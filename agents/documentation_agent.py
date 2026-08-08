from .base_agent import BaseAgent
from .prompts import DOCUMENTATION_PROMPT


class DocumentationAgent(BaseAgent):

    def run(self, project):
        prompt = DOCUMENTATION_PROMPT + project
        return self.generate(prompt)