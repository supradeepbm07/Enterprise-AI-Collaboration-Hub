from app.agents.base_agent import BaseAgent


class TestingAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "testing"

    @property
    def capabilities(self) -> list[str]:
        return [
            "test_generation",
            "test_analysis"
        ]

    def execute(self, task: str) -> dict:
        prompt = f"""
You are a senior software testing engineer.

Create a comprehensive testing strategy for:

{task}

Include:

1. Unit test cases
2. Integration test cases
3. Functional test cases
4. Edge cases
5. Negative test cases
6. API testing where applicable
7. Expected results
8. Important validation scenarios

Present the test cases in a structured and easy-to-follow format.
"""

        try:
            result = self.generate(prompt)

            return {
                "agent": self.name,
                "capability": "test_generation",
                "result": result
            }

        except Exception as e:
            return {
                "agent": self.name,
                "capability": "test_generation",
                "status": "failed",
                "error": str(e)
            }