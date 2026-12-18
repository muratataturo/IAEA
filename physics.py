"""Compatibility facade for the 2020 Physics class. Altitude defaults to metres."""

from iaea import atmosphere
from iaea.atmosphere import RADIUS


class Physics:
    def __init__(self, altitude, *, unit="m"):
        if unit not in ("m", "km"):
            raise ValueError("unit must be 'm' or 'km'")
        self.r0 = RADIUS / 1000
        self.altitude_m = altitude * (1000 if unit == "km" else 1)
        self.ref_K, self.T0, self.P0 = 273.15, 15, 101325
        sea = atmosphere(0)
        self.rou0, self.a0 = sea.density_kg_m3, sea.sound_speed_m_s
        self.mu0, self.kai0 = sea.dynamic_viscosity_pa_s, sea.kinematic_viscosity_m2_s
        self.geo_potential()

    def geo_potential(self):
        air = atmosphere(self.altitude_m)
        self.H = air.geopotential_m / 1000
        self.T, self.P = air.temperature_k, air.pressure_pa
        self.rou, self.a = air.density_kg_m3, air.sound_speed_m_s
        self.mu, self.kai = air.dynamic_viscosity_pa_s, air.kinematic_viscosity_m2_s

    # All properties are evaluated together, so repeated calls are idempotent.
    temperature_and_pressure = density = velocity = viscosity = dynamic_viscosity = geo_potential
