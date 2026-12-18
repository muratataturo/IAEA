import csv
import json
from dataclasses import replace
from math import nan

import pytest

from aircraft_params import AircraftParamsView
from data_driven import replace_database
from design_variables_controller import DesignVariablesController
from engine_params import EngineParams
from iaea import Cruise, DesignVariable, evaluate, lookup, read_table, sweep
from iaea.atmosphere import GRAVITY
from iaea.cli import main


def test_reference_and_force_balance(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    c = Cruise.from_catalog("a320", "cfm56")
    assert c == Cruise()
    assert AircraftParamsView("A320").main_wing_span == c.span_m
    assert EngineParams("CFM56").cruise_thrust == c.thrust_n
    assert lookup("engine", "CFM56")["fuel_type"] == "jet"
    assert lookup("aircraft", "A321") == lookup("aircraft", "A322")
    r = evaluate(c)
    weight = c.mass_kg * GRAVITY
    assert r.lift_coefficient * r.dynamic_pressure_pa * c.area_m2 == pytest.approx(weight)
    assert r.lift_to_drag == pytest.approx(r.lift_coefficient / r.drag_coefficient)
    assert r.zero_lift_drag_n + r.induced_drag_n == pytest.approx(r.required_thrust_n)
    assert r.required_thrust_n == pytest.approx(39278.84, abs=0.01)
    assert r.thrust_difference_n == pytest.approx(42000 - r.required_thrust_n)
    assert r.true_airspeed_m_s == pytest.approx(243.224, abs=0.001)
    assert evaluate(replace(c, engines=1)).thrust_difference_n < 0


@pytest.mark.parametrize(
    "case",
    [Cruise(), Cruise(altitude_m=0, mass_kg=25000), Cruise(mass_kg=110000, altitude_m=15000)],
)
def test_min_drag(case):
    m = evaluate(case).min_drag_mach
    minimum = evaluate(replace(case, mach=m))
    assert all(r.required_thrust_n >= minimum.required_thrust_n - 1e-7 for r in sweep(case))
    if 0.4 < m < 0.9:
        assert minimum.zero_lift_drag_n == pytest.approx(minimum.induced_drag_n)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"mach": 0},
        {"mass_kg": nan},
        {"engines": 1.5},
        {"efficiency": 2},
        {"area_m2": -1},
        {"span_m": 0},
        {"thrust_n": 0},
    ],
)
def test_invalid_case(kwargs):
    with pytest.raises(ValueError):
        Cruise(**kwargs)


def test_sweep():
    result = sweep(Cruise(), "altitude_m", 3)
    assert [v.air.altitude_m for v in result] == [0, 7500, 15000]
    with pytest.raises(ValueError):
        sweep(Cruise(), samples=1)
    with pytest.raises(ValueError):
        sweep(Cruise(), "fake")


def test_cli(capsys):
    assert main(["atmosphere", "0", "500"]) == 0
    assert json.loads(capsys.readouterr().out)[1]["altitude_m"] == 500
    main(["sweep", "--samples", "3", "--format", "csv", "--mass-kg", "71000"])
    data = list(csv.DictReader(capsys.readouterr().out.splitlines()))
    assert [float(row["mach"]) for row in data] == pytest.approx([0.4, 0.65, 0.9])
    assert float(data[0]["mass_kg"]) == 71000
    with pytest.raises(SystemExit) as exc:
        main(["cruise", "--aircraft", "unknown"])
    assert exc.value.code == 2


def test_csv_edit(tmp_path):
    f = tmp_path / "example.csv"
    f.write_text(",length,width\nA,1,2\n")
    replace_database("B", [3, 4], f)
    replace_database("A", [5, 6], f)
    assert read_table(f) == {"A": {"length": 5, "width": 6}, "B": {"length": 3, "width": 4}}
    with pytest.raises(ValueError):
        replace_database("B", [nan, 0], f)
    assert read_table(f)["B"]["length"] == 3
    f.write_text(",x\nA,1\nA,2\n")
    with pytest.raises(ValueError):
        read_table(f)


def test_design_variable():
    x = DesignVariable("span")
    x.set_bound([30, 40])
    x.set_val(35)
    assert x.normalize() == 0.5
    x.fixed(True)
    assert x.normalize() == 0
    x.set_norm_val(1)
    assert x.denormalize() == 35
    x.fixed(False)
    x.set_norm_val(0.75)
    assert x.denormalize() == 37.5
    x.set_bound([40, 40])
    x.set_val(40)
    assert x.normalize() == 0
    with pytest.raises(ValueError):
        x.set_norm_val(1.2)


def test_design_groups():
    controller = DesignVariablesController()
    assert len(controller.groups) == 9
    group = controller.groups["ms"]
    assert controller.variables[controller.ms_s_idx : controller.ms_f_idx] == group.m_dv_sets
    group.set_fix("altitude")
    group.create_dv_sets([lo for lo, _ in group.bounds])
    assert group.m_dv_sets[0].fix
    with pytest.raises(ValueError):
        group.create_dv_sets([1])
