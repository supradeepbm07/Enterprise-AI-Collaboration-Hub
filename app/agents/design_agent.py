from app.agents.base_agent import BaseAgent


class DesignAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "design"

    def execute(self, task: str) -> dict:

        return {
            "agent": "Design Agent",
            "result": f"Design created for {task}"
        }