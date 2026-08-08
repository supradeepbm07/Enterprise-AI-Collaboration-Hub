from app.agents.base_agent import BaseAgent


class DocumentationAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "documentation"

    @property
    def capabilities(self) -> list[str]:
        return [
            "documentation_generation"
        ]

    def execute(self, task: str) -> dict:
        prompt = f"""
You are a professional technical writer.

Create technical documentation for the following software project:

{task}

Include:

1. Project overview
2. Purpose
3. Main features
4. System components
5. Setup instructions
6. API usage where applicable
7. Basic usage instructions
8. Testing instructions
9. Important assumptions

Write the documentation so that another developer can understand and use the project.
"""

        try:
            result = self.generate(prompt)

            return {
                "agent": self.name,
                "capability": "documentation_generation",
                "result": result
            }

        except Exception as e:
            return {
                "agent": self.name,
                "capability": "documentation_generation",
                "status": "failed",
                "error": str(e)
            }