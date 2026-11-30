class AgencyDirector:
    _instance = None

    def __new__(cls, name):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self, name: str):
        if not hasattr(self, "name"):
            self.name = name


# AgencyDirector("bob")
# AgencyDirector("bob")
