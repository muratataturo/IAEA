"""Publish a versioned source snapshot of Creative Mode into AircraftPlot.

Both Vite builds, wheels and tests must work from an isolated checkout.
Only the named modules are shared. The application-specific host components
and 3D renderer are maintained independently.
"""

import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    src = Path(__file__).resolve().parents[1]
    dest = args.target.resolve()
    if not (dest / "aircraftplot/mesh.py").is_file():
        parser.error("Target must be the AircraftPlot project root")
    pairs = [
        ("CREATIVE.md", "CREATIVE.md"),
        ("examples", "examples"),
        ("web/tests/examples.spec.ts", "web/tests/examples.spec.ts"),
        ("web/public/crm.jpg", "web/public/crm.jpg"),
        ("iaea/creative", "aircraftplot/creative"),
        ("web/src/creative", "web/src/creative"),
        ("scripts/creative_web.py", "scripts/creative_web.py"),
        ("scripts/engineering_web.py", "scripts/engineering_web.py"),
        ("scripts/build_engineering.py", "scripts/build_engineering.py"),
        ("tests/test_engineering.py", "tests/test_engineering.py"),
        ("web/tests/engineering.spec.ts", "web/tests/engineering.spec.ts"),
        ("ENGINEERING.md", "ENGINEERING.md"),
        ("VOLUME.md", "VOLUME.md"),
        ("scripts/volume_web.py", "scripts/volume_web.py"),
        ("scripts/benchmark_euler.py", "scripts/benchmark_euler.py"),
        ("scripts/benchmark_paired.py", "scripts/benchmark_paired.py"),
        ("scripts/benchmark_cycle.py", "scripts/benchmark_cycle.py"),
        ("scripts/verify_cycle.py", "scripts/verify_cycle.py"),
        ("scripts/benchmark_relief.py", "scripts/benchmark_relief.py"),
        ("scripts/verify_relief.py", "scripts/verify_relief.py"),
        ("scripts/benchmark_equilibrium.py", "scripts/benchmark_equilibrium.py"),
        ("scripts/verify_equilibrium.py", "scripts/verify_equilibrium.py"),
        ("tests/test_relief.py", "tests/test_relief.py"),
        ("web/tests/relief.spec.ts", "web/tests/relief.spec.ts"),
        ("tests/test_crossflow.py", "tests/test_crossflow.py"),
        ("web/tests/sections.spec.ts", "web/tests/sections.spec.ts"),
        ("tests/test_paired.py", "tests/test_paired.py"),
        ("web/tests/paired.spec.ts", "web/tests/paired.spec.ts"),
        ("scripts/benchmark_material.py", "scripts/benchmark_material.py"),
        ("scripts/compare_euler.py", "scripts/compare_euler.py"),
        ("scripts/package_euler.py", "scripts/package_euler.py"),
        ("scripts/pack_wingbox.py", "scripts/pack_wingbox.py"),
        ("scripts/pack_flow.py", "scripts/pack_flow.py"),
        ("scripts/build_volume.py", "scripts/build_volume.py"),
        ("scripts/package_volume.py", "scripts/package_volume.py"),
        ("scripts/package_su2.py", "scripts/package_su2.py"),
        ("scripts/package_research.py", "scripts/package_research.py"),
        ("scripts/benchmark_crm.py", "scripts/benchmark_crm.py"),
        ("scripts/benchmark_wingbox.py", "scripts/benchmark_wingbox.py"),
        ("scripts/benchmark_tunnel.py", "scripts/benchmark_tunnel.py"),
        ("scripts/benchmark_fin.py", "scripts/benchmark_fin.py"),
        ("scripts/benchmark_rans.py", "scripts/benchmark_rans.py"),
        ("scripts/benchmark_prisms.py", "scripts/benchmark_prisms.py"),
        ("scripts/prism_web.py", "scripts/prism_web.py"),
        ("scripts/verify_prisms.py", "scripts/verify_prisms.py"),
        ("scripts/verify_wall_heat.py", "scripts/verify_wall_heat.py"),
        ("scripts/verify_tet_balance.py", "scripts/verify_tet_balance.py"),
        ("scripts/verify_transient.py", "scripts/verify_transient.py"),
        ("scripts/benchmark_transient.py", "scripts/benchmark_transient.py"),
        ("scripts/survey_web.py", "scripts/survey_web.py"),
        ("scripts/x57_web.py", "scripts/x57_web.py"),
        ("scripts/benchmark_x57.py", "scripts/benchmark_x57.py"),
        ("scripts/benchmark_sizing.py", "scripts/benchmark_sizing.py"),
        ("tests/test_transient.py", "tests/test_transient.py"),
        ("scripts/refinement_web.py", "scripts/refinement_web.py"),
        ("scripts/benchmark_refinement.py", "scripts/benchmark_refinement.py"),
        ("scripts/package_refinement.py", "scripts/package_refinement.py"),
        ("scripts/verify_refinement.py", "scripts/verify_refinement.py"),
        ("tests/test_refinement.py", "tests/test_refinement.py"),
        ("web/tests/refinement.spec.ts", "web/tests/refinement.spec.ts"),
        ("scripts/airframe_web.py", "scripts/airframe_web.py"),
        ("scripts/benchmark_airframes.py", "scripts/benchmark_airframes.py"),
        ("scripts/package_airframes.py", "scripts/package_airframes.py"),
        ("scripts/verify_airframes.py", "scripts/verify_airframes.py"),
        ("tests/test_airframes.py", "tests/test_airframes.py"),
        ("web/tests/airframes.spec.ts", "web/tests/airframes.spec.ts"),
        ("scripts/benchmark_quadratic.py", "scripts/benchmark_quadratic.py"),
        ("scripts/verify_quadratic.py", "scripts/verify_quadratic.py"),
        ("scripts/quadratic_web.py", "scripts/quadratic_web.py"),
        ("scripts/package_quadratic.py", "scripts/package_quadratic.py"),
        ("tests/test_quadratic.py", "tests/test_quadratic.py"),
        ("web/tests/quadratic.spec.ts", "web/tests/quadratic.spec.ts"),
        ("scripts/benchmark_pressure.py", "scripts/benchmark_pressure.py"),
        ("scripts/verify_pressure.py", "scripts/verify_pressure.py"),
        ("scripts/pressure_web.py", "scripts/pressure_web.py"),
        ("scripts/package_pressure.py", "scripts/package_pressure.py"),
        ("tests/test_pressure.py", "tests/test_pressure.py"),
        ("web/tests/pressure.spec.ts", "web/tests/pressure.spec.ts"),
        ("scripts/benchmark_placement.py", "scripts/benchmark_placement.py"),
        ("scripts/verify_placement.py", "scripts/verify_placement.py"),
        ("scripts/placement_web.py", "scripts/placement_web.py"),
        ("tests/test_placement.py", "tests/test_placement.py"),
        ("web/tests/placement.spec.ts", "web/tests/placement.spec.ts"),
        ("scripts/benchmark_balance.py", "scripts/benchmark_balance.py"),
        ("scripts/balance_web.py", "scripts/balance_web.py"),
        ("tests/test_balance.py", "tests/test_balance.py"),
        ("web/tests/balance.spec.ts", "web/tests/balance.spec.ts"),
        ("web/tests/weight.spec.ts", "web/tests/weight.spec.ts"),
        ("scripts/s10_design.py", "scripts/s10_design.py"),
        ("scripts/s10_optical.py", "scripts/s10_optical.py"),
        ("scripts/s10_signals.py", "scripts/s10_signals.py"),
        ("scripts/s10_crossings.py", "scripts/s10_crossings.py"),
        ("scripts/s10_recordings.py", "scripts/s10_recordings.py"),
        ("scripts/benchmark_s10.py", "scripts/benchmark_s10.py"),
        ("scripts/extract_s10.py", "scripts/extract_s10.py"),
        ("scripts/s10_web.py", "scripts/s10_web.py"),
        ("scripts/package_s10.py", "scripts/package_s10.py"),
        ("tests/test_s10.py", "tests/test_s10.py"),
        ("web/tests/s10.spec.ts", "web/tests/s10.spec.ts"),
        ("scripts/import_wake.py", "scripts/import_wake.py"),
        ("scripts/benchmark_wake.py", "scripts/benchmark_wake.py"),
        ("scripts/verify_wake.py", "scripts/verify_wake.py"),
        ("scripts/prepare_wake.py", "scripts/prepare_wake.py"),
        ("scripts/wake_web.py", "scripts/wake_web.py"),
        ("scripts/package_wake.py", "scripts/package_wake.py"),
        ("tests/test_wake.py", "tests/test_wake.py"),
        ("web/tests/wake.spec.ts", "web/tests/wake.spec.ts"),
        ("scripts/rotor_web.py", "scripts/rotor_web.py"),
        ("scripts/benchmark_rotor.py", "scripts/benchmark_rotor.py"),
        ("tests/test_rotor.py", "tests/test_rotor.py"),
        ("web/tests/rotor.spec.ts", "web/tests/rotor.spec.ts"),
        ("web/tests/flutter.spec.ts", "web/tests/flutter.spec.ts"),
        ("scripts/benchmark_flutter.py", "scripts/benchmark_flutter.py"),
        ("scripts/flutter_web.py", "scripts/flutter_web.py"),
        ("scripts/verify_flutter.py", "scripts/verify_flutter.py"),
        ("tests/test_flutter.py", "tests/test_flutter.py"),
        ("scripts/pulse_study.py", "scripts/pulse_study.py"),
        ("scripts/verify_pulse.py", "scripts/verify_pulse.py"),
        ("scripts/benchmark_pulse.py", "scripts/benchmark_pulse.py"),
        ("scripts/pulse_web.py", "scripts/pulse_web.py"),
        ("tests/test_dynamics.py", "tests/test_dynamics.py"),
        ("scripts/peak_accuracy.py", "scripts/peak_accuracy.py"),
        ("scripts/vibration_test.py", "scripts/vibration_test.py"),
        ("tests/test_vibration_test.py", "tests/test_vibration_test.py"),
        ("scripts/mode_web.py", "scripts/mode_web.py"),
        ("scripts/mode_studies.py", "scripts/mode_studies.py"),
        ("scripts/benchmark_modes.py", "scripts/benchmark_modes.py"),
        ("scripts/verify_modes.py", "scripts/verify_modes.py"),
        ("tests/test_modes.py", "tests/test_modes.py"),
        ("scripts/thermal_paths.py", "scripts/thermal_paths.py"),
        ("scripts/thermal_path_web.py", "scripts/thermal_path_web.py"),
        ("tests/test_expansion.py", "tests/test_expansion.py"),
        ("scripts/benchmark_expansion.py", "scripts/benchmark_expansion.py"),
        ("scripts/electric_cruise.py", "scripts/electric_cruise.py"),
        ("tests/test_cruise_performance.py", "tests/test_cruise_performance.py"),
        ("scripts/verify_margin.py", "scripts/verify_margin.py"),
        ("tests/test_fleet.py", "tests/test_fleet.py"),
        ("scripts/lift_web.py", "scripts/lift_web.py"),
        ("scripts/benchmark_lift.py", "scripts/benchmark_lift.py"),
        ("scripts/prism_levels.py", "scripts/prism_levels.py"),
        ("tests/test_prism_levels.py", "tests/test_prism_levels.py"),
        ("tests/test_lift.py", "tests/test_lift.py"),
        ("scripts/sensitivity_web.py", "scripts/sensitivity_web.py"),
        ("scripts/sizing_web.py", "scripts/sizing_web.py"),
        ("scripts/benchmark_margin.py", "scripts/benchmark_margin.py"),
        ("tests/test_survey.py", "tests/test_survey.py"),
        ("tests/test_x57.py", "tests/test_x57.py"),
        ("scripts/benchmark_sensitivity.py", "scripts/benchmark_sensitivity.py"),
        ("scripts/benchmark_wall_heat.py", "scripts/benchmark_wall_heat.py"),
        ("scripts/wall_heat_web.py", "scripts/wall_heat_web.py"),
        ("scripts/package_prisms.py", "scripts/package_prisms.py"),
        ("tests/test_wall_heat.py", "tests/test_wall_heat.py"),
        ("tests/test_prisms.py", "tests/test_prisms.py"),
        ("web/tests/prisms.spec.ts", "web/tests/prisms.spec.ts"),
        ("scripts/benchmark_skin.py", "scripts/benchmark_skin.py"),
        ("scripts/benchmark_elastic.py", "scripts/benchmark_elastic.py"),
        ("scripts/check_lateral.py", "scripts/check_lateral.py"),
        ("scripts/example_surface.py", "scripts/example_surface.py"),
        ("scripts/verify_volume.py", "scripts/verify_volume.py"),
        ("tests/test_euler.py", "tests/test_euler.py"),
        ("tests/test_volume.py", "tests/test_volume.py"),
        ("tests/test_wingbox.py", "tests/test_wingbox.py"),
        ("web/tests/volume.spec.ts", "web/tests/volume.spec.ts"),
        ("scripts/sources/OpenAP-data.zip", "scripts/sources/OpenAP-data.zip"),
        ("scripts/sources/Hirsch-2022.xlsx", "scripts/sources/Hirsch-2022.xlsx"),
        ("scripts/sources/literature.py", "scripts/sources/literature.py"),
        ("scripts/sources/normalize.py", "scripts/sources/normalize.py"),
        ("scripts/sources/wikimedia.py", "scripts/sources/wikimedia.py"),
        ("scripts/sources/README.md", "scripts/sources/README.md"),
        ("web/tests/creative.spec.ts", "web/tests/creative.spec.ts"),
        ("tests/test_creative.py", "tests/test_creative.py"),
    ]
    diffs = []
    for origin, snapshot in pairs:
        source = src / origin
        if not source.exists():
            if args.check:
                diffs.append(origin)
            continue
        files = [source] if source.is_file() else sorted(source.rglob("*"))
        for p in files:
            if not p.is_file() or "__pycache__" in p.parts or p.name.startswith("."):
                continue
            output = (
                dest / snapshot if source.is_file() else dest / snapshot / p.relative_to(source)
            )
            if output.is_file() and output.read_bytes() == p.read_bytes():
                continue
            if args.check:
                diffs.append(str(output.relative_to(dest)))
            else:
                output.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(p, output)
    if diffs:
        parser.error("Snapshot differs: " + ", ".join(diffs))
    print("Shared Creative Mode snapshot is current.")


if __name__ == "__main__":
    main()
