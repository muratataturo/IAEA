"""Legacy engine attribute access without pandas or logging side effects."""

from iaea import lookup
from iaea.catalog import DATA


class EngineParams:
    def __init__(self, engine_name):
        self.engine_name = engine_name
        self.engine_database_path = str(DATA / "engine.csv")
        self.setting()

    def setting(self):
        self.__dict__.update(lookup("engine", self.engine_name))
