"""Share Python constants, original CSV inputs and reference cases with the web app."""

import json
from dataclasses import asdict, replace
from pathlib import Path

from iaea import Cruise, creative, evaluate
from iaea.atmosphere import GAMMA, GAS, GRAVITY, LAYERS, RADIUS
from iaea.cruise import LIMITS
from scripts.creative_web import build

root = Path(__file__).resolve().parents[1] / "web/src/generated"
root.mkdir(parents=True, exist_ok=True)
base = Cruise.from_catalog()
constants = {
    "radius": RADIUS,
    "gravity": GRAVITY,
    "gamma": GAMMA,
    "gas": GAS,
    "layers": LAYERS,
    "limits": LIMITS,
    "initial": asdict(base),
}
(root / "constants.json").write_text(json.dumps(constants, indent=2))
cases = [
    base,
    replace(base, altitude_m=0, mach=0.4),
    replace(base, altitude_m=500, mass_kg=71000),
    replace(
        base,
        altitude_m=15000,
        engines=4,
        area_m2=145,
        span_m=38,
        mach=0.9,
        cd0=0.015,
        efficiency=0.75,
        thrust_n=23000,
    ),
]
(root / "expected.json").write_text(json.dumps([evaluate(c).row() for c in cases], indent=2))

build(creative)
