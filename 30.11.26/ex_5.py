"""
Exercise 5: Polymorphism with Multiple Agents Objective:
Demonstrate polymorphism in Python.
Create another subclass of Agent called CyberAgent.
Add a property specialty (e.g., “hacking”).
Override the report() method so that it includes the specialty.

Write a function that takes a list of Agent objects
(including subclasses) and calls their report()
method to show polymorphism in action.
"""

from ex_1 import Agent


class CyberAgent(Agent):
    def __init__(self, code_name, clearance_level, specialty: str):
        super().__init__(code_name, clearance_level)
        self.specialty = specialty

    @property
    def specialty(self):
        return self._specialty

    @specialty.setter
    def specialty(self, specialty: str):
        self._specialty = specialty

    def report(self):
        return super().report() + f"\nspecialty: [{self.specialty}]"


def report_agents(agents: list[Agent]):
    for agent in agents:
        print(agent.report())
