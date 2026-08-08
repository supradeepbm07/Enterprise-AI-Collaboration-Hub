from app.agents.base_agent import BaseAgent


class DocumentationAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "documentation"

    def execute(self, task: str) -> dict:

        return {
            "agent": "Documentation Agent",
            "result": f"Documentation created for {task}"
        }