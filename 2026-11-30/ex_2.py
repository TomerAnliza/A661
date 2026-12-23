"""
📡 Exercise 2:
Add a Mission Class and Use Composition Objective:
Understand how classes can interact via object composition.
Create a class called Mission that includes:
    mission_name (string)
    target_location (string)
    assigned_agent (an Agent object) and a method to assign it.

    A method brief() that prints: Mission: [mission_name], Target: [target_location], Agent: [code_name]
"""

from ex_1 import Agent


class Mission:
    def __init__(self, mission_name: str, target_location: str, assigned_agent: Agent):
        self.mission_name = mission_name
        self.target_location = target_location
        self.set_agent(assigned_agent)

    def set_agent(self, assigned_agent: Agent):
        self.assigned_agent = assigned_agent

    def get_agent(self):
        return self.assigned_agent

    def brief(self):
        return f"Mission: [{self.mission_name}], Target: [{self.target_location}], Agent: [{self.assigned_agent.code_name}]"


class Person:
    def __init__(self, name):
        # uses the @property setter
        self.name = name

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, name: str):
        if not len(name) > 1:
            raise ValueError("name must contain at least 1 char")
        self._name = name
