"""The iaea command line. JSON and CSV both use the same flat SI schema."""

import argparse
import csv
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

from .atmosphere import atmosphere
from .catalog import DATA
from .cruise import LIMITS, Cruise, evaluate, sweep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="iaea", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("atmosphere", "cruise", "sweep"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--format", choices=("json", "csv"), default="json")
        if name == "atmosphere":
            cmd.add_argument("altitude_m", type=float, nargs="+")
            continue
        cmd.add_argument("--aircraft", default="A320")
        cmd.add_argument("--engine", default="CFM56")
        cmd.add_argument("--data", type=Path, default=DATA, help="directory containing both CSVs")
        for key, (lo, hi) in LIMITS.items():
            cmd.add_argument(
                "--" + key.replace("_", "-"),
                type=int if key == "engines" else float,
                help=f"range {lo} to {hi}",
            )
        if name == "sweep":
            cmd.add_argument("--vary", choices=("mach", "altitude_m"), default="mach")
            cmd.add_argument("--samples", default=101, type=int)
    args = parser.parse_args(argv)
    try:
        if args.command == "atmosphere":
            rows = [asdict(atmosphere(z)) for z in args.altitude_m]
        else:
            base = Cruise.from_catalog(args.aircraft, args.engine, args.data)
            case = replace(
                base, **{key: vars(args)[key] for key in LIMITS if vars(args)[key] is not None}
            )
            values = (
                [evaluate(case)]
                if args.command == "cruise"
                else sweep(case, args.vary, args.samples)
            )
            rows = [value.row() for value in values]
    except (KeyError, ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    if args.format == "csv":
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(json.dumps(rows, indent=2, allow_nan=False))
    return 0
