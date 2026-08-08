from dotenv import load_dotenv

from agents.requirement_agent import RequirementAgent
from agents.design_agent import DesignAgent
from agents.testing_agent import TestingAgent
from agents.documentation_agent import DocumentationAgent

load_dotenv()

project = """
Enterprise AI Collaboration Hub:
Dynamic Interoperability for Cross-Vendor AI Agents

The system enables AI agents from different vendors
(Gemini, OpenAI, Claude, etc.)
to communicate, collaborate, and execute enterprise workflows.
"""

print("=" * 80)
print("Requirement Agent")
print("=" * 80)

requirement = RequirementAgent()
req = requirement.run(project)

print(req)

with open("docs/requirements.md", "w", encoding="utf-8") as f:
    f.write(req)

print("✅ requirements.md saved successfully!")

print("=" * 80)
print("Design Agent")
print("=" * 80)

design = DesignAgent()
design_output = design.run(project)

print(design_output)

with open("docs/design.md", "w", encoding="utf-8") as f:
    f.write(design_output)

print("✅ design.md saved successfully!")

print("=" * 80)
print("Testing Agent")
print("=" * 80)

testing = TestingAgent()
testing_output = testing.run(project)

print(testing_output)

with open("docs/testing.md", "w", encoding="utf-8") as f:
    f.write(testing_output)

print("✅ testing.md saved successfully!")

print("=" * 80)
print("Documentation Agent")
print("=" * 80)

documentation = DocumentationAgent()
doc = documentation.run(project)

print(doc)

with open("docs/README.md", "w", encoding="utf-8") as f:
    f.write(doc)

print("\n✅ README.md saved successfully!")
