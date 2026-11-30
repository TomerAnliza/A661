"""
Exercise 1: Create an Agent Class Create a class called Agent that includes:
code_name (string)
clearance_level (integer)
A method report() that prints:Agent [code_name] reporting. Clearance Level: [clearance_level]
"""

from inspect import cleandoc


class Agent:
    total_agents = 0

    def __init__(self, code_name: str, clearance_level: int):
        self.code_name = code_name
        self.clearance_level = clearance_level
        Agent.total_agents += 1

    def __del__(self):
        Agent.total_agents -= 1

    @staticmethod
    def get_total_agents():
        print(Agent.total_agents)

    @property
    def clearance_level(self):
        return self._clearance_level

    @clearance_level.setter
    def clearance_level(self, clearance_level: str):
        if not 1 <= self.clearance_level <= 10:
            raise ValueError("clearance_level must be between 1-10")
        self._clearance_level = clearance_level

    def report(self):
        return cleandoc(
            f"""
                {type(self).__name__} [{self.code_name}] reporting.
                Clearance Level: [{self.clearance_level}]
            """
        ).strip()
