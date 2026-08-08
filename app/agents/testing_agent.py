from app.agents.base_agent import BaseAgent


class TestingAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "testing"

    def execute(self, task: str) -> dict:

        return {
            "agent": "Testing Agent",
            "result": f"Testing completed for {task}"
        }