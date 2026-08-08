from app.agents.base_agent import BaseAgent


class RequirementAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "requirement"

    @property
    def capabilities(self) -> list[str]:
        return [
            "requirement_analysis",
            "requirement_generation"
        ]

    def execute(self, task: str) -> dict:
        prompt = f"""
You are a professional software requirements analyst.

Analyze the following software development task:

{task}

Generate clear and structured software requirements.

Include:
1. Functional requirements
2. Non-functional requirements
3. User roles
4. Main features
5. Important constraints
6. Acceptance criteria

Keep the response practical and suitable for a software development team.
"""

        try:
            result = self.generate(prompt)

            return {
                "agent": self.name,
                "capability": "requirement_analysis",
                "result": result
            }

        except Exception as e:
            return {
                "agent": self.name,
                "capability": "requirement_analysis",
                "status": "failed",
                "error": str(e)
            }