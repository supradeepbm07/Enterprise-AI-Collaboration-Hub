from .base_agent import BaseAgent
from .prompts import REQUIREMENT_PROMPT


class RequirementAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "requirement"

    def execute(self, task: str) -> dict:
        prompt = REQUIREMENT_PROMPT + task

        try:
            result = self.generate(prompt)

            return {
                "agent": "Requirement Agent",
                "result": result
            }

        except Exception as e:
            return {
                "agent": "Requirement Agent",
                "result": f"Agent execution failed: {str(e)}"
            }