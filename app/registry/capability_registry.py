from app.agents.requirement_agent import RequirementAgent
from app.agents.design_agent import DesignAgent
from app.agents.testing_agent import TestingAgent
from app.agents.documentation_agent import DocumentationAgent


class CapabilityRegistry:

    def __init__(self):

        # Register all available agents
        self.agents = [
            RequirementAgent(),
            DesignAgent(),
            TestingAgent(),
            DocumentationAgent()
        ]

    def get_all_agents(self):
        """Return all registered agents."""
        return self.agents

    def get_agents_by_capabilities(self, required_capabilities: list[str]):
        """
        Return only the agents that provide at least
        one of the required capabilities.
        """

        selected_agents = []

        for agent in self.agents:

            agent_capabilities = set(agent.capabilities)

            if agent_capabilities.intersection(required_capabilities):
                selected_agents.append(agent)

        return selected_agents

    def get_agent_capabilities(self):
        """Return the capabilities provided by every registered agent."""

        return {
            agent.name: agent.capabilities
            for agent in self.agents
        }