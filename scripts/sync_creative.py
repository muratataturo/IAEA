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
