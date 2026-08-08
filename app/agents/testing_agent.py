from .base_agent import BaseAgent
from .prompts import TESTING_PROMPT


class TestingAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "testing"

    def execute(self, task: str) -> dict:
        prompt = TESTING_PROMPT + task

        try:
            result = self.generate(prompt)

            return {
                "agent": "Testing Agent",
                "result": result
            }

        except Exception as e:
            return {
                "agent": "Testing Agent",
                "result": f"Agent execution failed: {str(e)}"
            }