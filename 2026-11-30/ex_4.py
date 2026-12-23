"""
💻 Exercise 4: Inheritance with Specialized Agents Objective:
Use inheritance to extend class functionality.
Create a subclass of Agent called FieldAgent.
Add a new property region (string).
Override the report() method so that it also prints the region.
"""

from ex_1 import Agent


class FieldAgent(Agent):
    def __init__(self, code_name, clearance_level, region: str):
        super().__init__(code_name, clearance_level)
        self.region = region

    @property
    def region(self):
        return self._region

    @region.setter
    def region(self, region: str):
        self._region = region

    def report(self):
        return super().report() + f"\nRegion: [{self.region}]"