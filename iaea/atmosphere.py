"""Dry standard atmosphere in SI units, using the first seven USSA 1976 layers."""

from dataclasses import dataclass
from math import exp, isfinite, sqrt

RADIUS = 6_356_766.0
GRAVITY = 9.80665
GAS = 8314.32 / 28.9644
GAMMA = 1.4
# Top geopotential height (m), lapse rate (K/m).
LAYERS = (
    (11_000, -0.0065),
    (20_000, 0.0),
    (32_000, 0.001),
    (47_000, 0.0028),
    (51_000, 0.0),
    (71_000, -0.0028),
    (84_852, -0.002),
)


@dataclass(frozen=True, slots=True)
class Atmosphere:
    altitude_m: float
    geopotential_m: float
    temperature_k: float
    pressure_pa: float
    density_kg_m3: float
    sound_speed_m_s: float
    dynamic_viscosity_pa_s: float
    kinematic_viscosity_m2_s: float


def atmosphere(altitude_m: float) -> Atmosphere:
    """Evaluate geometric altitude in metres. Assume constant molecular mass."""
    if not isfinite(altitude_m) or not 0 <= altitude_m <= 86_000:
        raise ValueError("geometric altitude must be between 0 and 86000 m")
    h = RADIUS * altitude_m / (RADIUS + altitude_m)
    t, p, base = 288.15, 101325.0, 0.0
    for top, rate in LAYERS:
        # The last tabulated height is rounded to the nearest metre.
        dh = (h if top == LAYERS[-1][0] else min(h, top)) - base
        end = t + rate * dh
        if rate:
            p *= (end / t) ** (-GRAVITY / (GAS * rate))
        else:
            p *= exp(-GRAVITY * dh / (GAS * t))
        t, base = end, top
        if h <= top:
            break
    rho = p / (GAS * t)
    mu = 1.458e-6 * t**1.5 / (t + 110.4)
    return Atmosphere(altitude_m, h, t, p, rho, sqrt(GAMMA * GAS * t), mu, mu / rho)
