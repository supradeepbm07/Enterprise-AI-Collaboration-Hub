from app.agents.requirement_agent import RequirementAgent
from app.agents.design_agent import DesignAgent
from app.agents.testing_agent import TestingAgent
from app.agents.documentation_agent import DocumentationAgent


class CapabilityRegistry:

    def __init__(self):

        self.workflows = {

            "software_development":[

                RequirementAgent(),

                DesignAgent(),

                TestingAgent(),

                DocumentationAgent()

            ]

        }

    def get_workflow(self, workflow_name):

        return self.workflows.get(workflow_name, [])