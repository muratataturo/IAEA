"""Conceptual steady, level flight with a parabolic drag polar."""

from dataclasses import asdict, dataclass, replace
from math import isfinite, pi
from pathlib import Path

from .atmosphere import GRAVITY, Atmosphere, atmosphere
from .catalog import DATA, lookup


@dataclass(frozen=True, slots=True)
class Cruise:
    """An SI-unit design point. Thrust is a fixed reference per engine."""

    altitude_m: float = 10668
    mach: float = 0.82
    mass_kg: float = 64000
    area_m2: float = 122.6
    span_m: float = 34.1
    cd0: float = 0.020
    efficiency: float = 0.82
    thrust_n: float = 21000
    engines: int = 2

    def __post_init__(self):
        for name, value in asdict(self).items():
            lo, hi = LIMITS[name]
            if not isfinite(value) or not lo <= value <= hi:
                raise ValueError(f"{name} must be between {lo} and {hi}")
        if type(self.engines) is not int:
            raise ValueError("engines must be an integer")

    @classmethod
    def from_catalog(cls, aircraft: str = "A320", engine: str = "CFM56", directory: Path = DATA):
        """Use the indicated CSV rows. Cruise mass and polar are illustrative assumptions."""
        airframe = lookup("aircraft", aircraft, directory)
        power = lookup("engine", engine, directory)
        return cls(
            altitude_m=airframe["cruise_altitude"],
            mach=airframe["cruise_mach"],
            area_m2=airframe["wing_area"],
            span_m=airframe["width"],
            thrust_n=power["cruise_thrust"],
        )


# The interactive lab's study domain. These are input bounds, not performance limits.
LIMITS = {
    "altitude_m": (0, 15000),
    "mach": (0.4, 0.9),
    "mass_kg": (25000, 110000),
    "area_m2": (60, 240),
    "span_m": (20, 56),
    "cd0": (0.01, 0.04),
    "efficiency": (0.6, 0.95),
    "thrust_n": (5000, 60000),
    "engines": (1, 4),
}


@dataclass(frozen=True, slots=True)
class Result:
    case: Cruise
    air: Atmosphere
    true_airspeed_m_s: float
    dynamic_pressure_pa: float
    aspect_ratio: float
    lift_coefficient: float
    drag_coefficient: float
    zero_lift_drag_n: float
    induced_drag_n: float
    required_thrust_n: float
    reference_thrust_n: float
    thrust_difference_n: float
    lift_to_drag: float
    min_drag_mach: float

    def row(self) -> dict[str, float]:
        """Flatten to a single CSV-friendly record with SI names."""
        fields = asdict(self)
        return {**fields.pop("case"), **fields.pop("air"), **fields}


def evaluate(case: Cruise) -> Result:
    """Return the forces and the Mach number minimizing model drag in the study range."""
    air = atmosphere(case.altitude_m)
    v = case.mach * air.sound_speed_m_s
    q = 0.5 * air.density_kg_m3 * v**2
    ar = case.span_m**2 / case.area_m2
    k = 1 / (pi * case.efficiency * ar)
    weight = GRAVITY * case.mass_kg
    cl = weight / (q * case.area_m2)
    cdi = k * cl**2
    d0 = q * case.area_m2 * case.cd0
    di = q * case.area_m2 * cdi
    drag = d0 + di
    reference = case.thrust_n * case.engines
    # At the interior minimum the two contributions to drag are equal.
    best = case.mach * (di / d0) ** 0.25
    lo, hi = LIMITS["mach"]
    return Result(
        case,
        air,
        v,
        q,
        ar,
        cl,
        case.cd0 + cdi,
        d0,
        di,
        drag,
        reference,
        reference - drag,
        weight / drag,
        min(hi, max(lo, best)),
    )


def sweep(case: Cruise, variable: str = "mach", samples: int = 101) -> list[Result]:
    """Sweep one coordinate over its full domain, including both endpoints."""
    if variable not in ("mach", "altitude_m"):
        raise ValueError("variable must be mach or altitude_m")
    if type(samples) is not int or not 2 <= samples <= 10001:
        raise ValueError("samples must be an integer from 2 to 10001")
    lo, hi = LIMITS[variable]
    return [
        evaluate(replace(case, **{variable: lo + (hi - lo) * i / (samples - 1)}))
        for i in range(samples)
    ]
