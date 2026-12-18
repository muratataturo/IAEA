from math import inf, nan

import pytest

from iaea import atmosphere
from iaea.atmosphere import GAS, RADIUS
from physics import Physics


def test_sea_level():
    sea = atmosphere(0)
    assert sea.temperature_k == 288.15
    assert sea.pressure_pa == 101325
    assert sea.density_kg_m3 == pytest.approx(1.225)
    assert sea.sound_speed_m_s == pytest.approx(340.294, abs=0.001)
    assert sea.dynamic_viscosity_pa_s == pytest.approx(1.7894e-5, rel=0.0001)


# US Standard Atmosphere 1976, rounded base values at *geopotential* altitudes.
@pytest.mark.parametrize(
    ("h", "t", "p"),
    [
        (11000, 216.65, 22632.06),
        (20000, 216.65, 5474.89),
        (32000, 228.65, 868.019),
        (47000, 270.65, 110.906),
        (51000, 270.65, 66.939),
        (71000, 214.65, 3.9564),
        (84852, 186.946, 0.37338),
    ],
)
def test_layer_boundaries(h, t, p):
    altitude = h * RADIUS / (RADIUS - h)
    a = atmosphere(altitude)
    assert a.temperature_k == pytest.approx(t)
    assert a.pressure_pa == pytest.approx(p, rel=0.0001)
    above, below = atmosphere(altitude + 0.01), atmosphere(altitude - 0.01)
    assert above.pressure_pa < a.pressure_pa < below.pressure_pa
    assert above.pressure_pa == pytest.approx(below.pressure_pa, rel=5e-6)
    assert a.pressure_pa == pytest.approx(a.density_kg_m3 * GAS * t)
    assert a.dynamic_viscosity_pa_s == pytest.approx(a.kinematic_viscosity_m2_s * a.density_kg_m3)


@pytest.mark.parametrize("z", [-1, 86001, nan, inf])
def test_reject_invalid_altitude(z):
    with pytest.raises(ValueError):
        atmosphere(z)


def test_units_and_repeated_calls():
    p = Physics(500)
    p.geo_potential()
    p.temperature_and_pressure()
    assert p.T == pytest.approx(284.90026)
    assert p.P == pytest.approx(95461.29)
    assert p.P == Physics(0.5, unit="km").P
    assert atmosphere(999).pressure_pa > atmosphere(1000).pressure_pa
    assert atmosphere(86000).density_kg_m3 > 0
    with pytest.raises(ValueError):
        Physics(10, unit="nm")
