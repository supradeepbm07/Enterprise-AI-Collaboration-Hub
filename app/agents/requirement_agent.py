from app.agents.base_agent import BaseAgent


class RequirementAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "requirement"

    def execute(self, task: str) -> dict:

        return {
            "agent": "Requirement Agent",
            "result": f"Requirements generated for {task}"
        }