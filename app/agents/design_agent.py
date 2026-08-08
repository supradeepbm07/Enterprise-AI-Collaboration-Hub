from .base_agent import BaseAgent
from .prompts import DESIGN_PROMPT


class DesignAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "design"

    def execute(self, task: str) -> dict:
        prompt = DESIGN_PROMPT + task

        try:
            result = self.generate(prompt)

            return {
                "agent": "Design Agent",
                "result": result
            }

        except Exception as e:
            return {
                "agent": "Design Agent",
                "result": f"Agent execution failed: {str(e)}"
            }