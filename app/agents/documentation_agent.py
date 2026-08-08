from .base_agent import BaseAgent
from .prompts import DOCUMENTATION_PROMPT


class DocumentationAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "documentation"

    def execute(self, task: str) -> dict:
        prompt = DOCUMENTATION_PROMPT + task

        try:
            result = self.generate(prompt)

            return {
                "agent": "Documentation Agent",
                "result": result
            }

        except Exception as e:
            return {
                "agent": "Documentation Agent",
                "result": f"Agent execution failed: {str(e)}"
            }