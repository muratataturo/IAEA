"""Compatibility groups preserving the original variable names, bounds and list APIs."""

from iaea.variables import DesignVariable


class _Group:
    def _setup(self, prefix, short, specs):
        self.index = {name: index for index, name in enumerate(specs)}
        self.variables = [DesignVariable(name) for name in specs]
        self.bounds = list(specs.values())
        for variable, bounds in zip(self.variables, self.bounds, strict=True):
            variable.set_bound(bounds)
        self.flags = [False] * len(specs)
        setattr(self, prefix + "_dv_names", list(specs))
        setattr(self, prefix + "_dv_idx_dict", self.index)
        setattr(self, prefix + "_boundaries", self.bounds)
        setattr(self, prefix + "_fix_flags", self.flags)
        setattr(self, prefix + "_dv_num", len(specs))
        setattr(self, short + "_dv_sets", self.variables)

    def set_bounds(self, name, bounds):
        index = self.index[name]
        self.variables[index].set_bound(bounds)
        self.bounds[index] = list(bounds)

    def set_fix(self, name, flag=True):
        index = self.index[name]
        self.flags[index] = bool(flag)
        if self.variables[index].val is not None:
            self.variables[index].fixed(flag)

    def create_dv_sets(self, values):
        if len(values) != len(self.variables):
            raise ValueError(f"Expected {len(self.variables)} design values")
        for i, variable in enumerate(self.variables):
            variable.fixed(False)
            variable.set_val(values[i])
            variable.set_bound(self.bounds[i])
            variable.fixed(self.flags[i])
        return self.variables


class AircraftFuselageDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "aircraft_fuselage",
            "fl",
            {
                "fuselage_length": [30, 40],
                "s1_h": [0, 1],
                "s2_h": [0, 1],
                "s3_h": [0, 1],
                "s1_v": [0, 1],
                "s2_v": [0, 1],
                "s3_v": [0, 1],
            },
        )
        self.fuselage_dv_num = len(self.variables)


class AircraftWingDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "aircraft_wing",
            "aw",
            {
                "main wing span": [30, 40],
                "main wing AR": [8, 10],
                "main wing taper ratio": [0.2, 0.3],
                "main wing tc ratio": [0.1, 0.2],
                "main wing retreat angle": [20, 30],
                "horizontal wing span": [10, 15],
                "horizontal wing aspect ratio": [1.5, 3.0],
                "horizontal wing taper ratio": [0.2, 0.3],
                "horizontal wing tc ratio": [0.1, 0.2],
                "horizontal wing retreat angle": [25, 35],
                "vertical wing span": [5, 10],
                "vertical wing AR": [1.0, 2.0],
                "vertical wing taper ratio": [0.2, 0.3],
                "vertical wing tc ratio": [0.1, 0.2],
                "vertical wing retreat angle": [40, 50],
            },
        )


class AircraftPerformanceDesignVariable(_Group):
    def __init__(self):
        self._setup("aircraft_performance", "ap", {"attack of angle": [0, 6]})


class EngineDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "engine",
            "e",
            {
                "OPR": [20, 40],
                "TIT": [1200, 1500],
                "BPR": [2, 8],
                "FPR": [1.2, 1.7],
                "Nen": [1, 4],
                "technical level": [3, 4],
                "cool air lpt rate": [0.0, 0.1],
                "cool air hpt rate": [0.0, 0.2],
                "engine material quality": [0.5, 1.0],
                "fan stage number": [1, 2],
                "lpc stage number": [2, 4],
                "hpc stage number": [8, 10],
                "hpt stage number": [1, 3],
                "lpt stage number": [1, 5],
                "fan load factor": [0.1, 0.4],
                "lpc load factor": [0.1, 0.4],
                "hpc load factor": [0.3, 0.5],
                "hpt load factor": [1.3, 1.6],
                "lpt load factor": [1.3, 1.6],
                "BPRe": [0, 10],
                "FPRe": [0, 1.5],
                "Nfan": [1, 10],
                "engine electric efficiency": [0.9, 0.99],
                "engine electric density": [0.052, 0.52],
            },
        )


class JointAircraftDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "aircraft_mounting",
            "am",
            {
                "main wing coefficient x": [0, 1],
                "main wing coefficient z": [0, 1],
                "horizontal wing coefficient x": [0, 1],
                "horizontal wing coefficient z": [0, 1],
                "vertical wing coefficient x": [0, 1],
                "vertical wing coefficient z": [0, 1],
            },
        )


class JointEngineDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "engine_mounting",
            "em",
            {
                "core engine mounting coefficient x": [0, 1],
                "core engine mounting coefficient y": [0, 1],
                "core engine moiunting turnover angle": [0, 90],
                "core engine sign": [-1, 1],
                "distributed engine mounting coefficient x": [0, 1],
                "distributed engine mounting coefficient y": [0, 1],
                "distributed engine mounting turnover angle": [0, 90],
                "distributed engine sign": [-1, 1],
            },
        )


class ElectricDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "electric", "e", {"material level": [0.1, 1.0], "battery electric density": [5.2, 10.0]}
        )


class BLIDesignVariable(_Group):
    def __init__(self):
        self._setup("bli", "bli", {"distortion angle": [0, 120]})


class MissionDesignVariable(_Group):
    def __init__(self):
        self._setup(
            "mission",
            "m",
            {
                "altitude": [10000, 14000],
                "mach number": [0.7, 0.9],
                "thrust at off design point": [120000, 150000],
                "lift by drag": [15, 17],
                "cruise range": [4500, 5000],
                "max takeoff weight": [75000, 80000],
                "passenger number": [100, 200],
                "fuel coefficient": [0.4, 0.7],
                "cargo weight": [6000, 7000],
                "cargo volume": [30, 40],
            },
        )


class DesignVariablesController:
    """Offsets into one flattened vector, with exclusive end indices."""

    def __init__(self):
        self.groups = {
            "fl": AircraftFuselageDesignVariable(),
            "wi": AircraftWingDesignVariable(),
            "pf": AircraftPerformanceDesignVariable(),
            "e": EngineDesignVariable(),
            "ja": JointAircraftDesignVariable(),
            "je": JointEngineDesignVariable(),
            "el": ElectricDesignVariable(),
            "bli": BLIDesignVariable(),
            "ms": MissionDesignVariable(),
        }
        self.variables = []
        for prefix, group in self.groups.items():
            setattr(self, prefix + "_s_idx", len(self.variables))
            self.variables.extend(group.variables)
            setattr(self, prefix + "_f_idx", len(self.variables))


if __name__ == "__main__":
    for variable in DesignVariablesController().variables:
        print(variable.name, variable.bound)
