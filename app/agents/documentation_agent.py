class DocumentationAgent:

    name = "documentation"

    def execute(self, task):

        return {

            "agent":"Documentation Agent",

            "result":f"Documentation created for {task}"

        }