from app.registry.capability_registry import CapabilityRegistry


class Coordinator:

    def __init__(self):
        self.registry = CapabilityRegistry()

    def process(self, task: str):

        print(f"Received Task: {task}")

        workflow = self.registry.get_workflow("software_development")

        results = {}

        for agent in workflow:
            results[agent.name] = agent.execute(task)

        return {
            "status": "success",
            "task": task,
            "results": results
        }