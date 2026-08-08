from app.agents.base_agent import BaseAgent


class DesignAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "design"

    @property
    def capabilities(self) -> list[str]:
        return [
            "ui_design",
            "architecture_design"
        ]

    def execute(self, task: str) -> dict:
        prompt = f"""
You are a senior software architect and UI/UX designer.

Design a solution for the following software development task:

{task}

Provide:

1. High-level system architecture
2. Main components
3. Component responsibilities
4. Data flow
5. API requirements
6. Database considerations
7. UI/UX structure where applicable
8. Recommended technology choices

Present the design in a clear and practical format that developers can implement.
"""

        try:
            result = self.generate(prompt)

            return {
                "agent": self.name,
                "capability": "architecture_design",
                "result": result
            }

        except Exception as e:
            return {
                "agent": self.name,
                "capability": "architecture_design",
                "status": "failed",
                "error": str(e)
            }