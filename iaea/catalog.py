"""Read the repository's original tables from a checkout or an installed wheel."""

import csv
from math import isfinite
from pathlib import Path

DATA = Path(__file__).with_name("data")
if not DATA.is_dir():
    DATA = Path(__file__).resolve().parents[1] / "DataBase"


def read_table(path: Path) -> dict[str, dict[str, float | str]]:
    """Return named numeric records and the engine fuel type, preserving column names."""
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader, [])[1:]
        if not header or len(set(header)) != len(header):
            raise ValueError(f"Missing or duplicate columns in {path}")
        for row in reader:
            if not row:
                continue
            key = row[0].strip()
            if not key or key in result or len(row) != len(header) + 1:
                raise ValueError(f"Invalid or duplicate row at {path}:{reader.line_num}")
            record = {}
            for column, raw in zip(header, row[1:], strict=True):
                if column == "fuel_type":
                    record[column] = raw
                else:
                    number = float(raw)
                    if not isfinite(number):
                        raise ValueError(f"Non-finite {column} for {key}")
                    record[column] = number
            result[key] = record
    return result


def lookup(table: str, name: str, directory: Path = DATA) -> dict[str, float | str]:
    if table not in ("aircraft", "engine"):
        raise ValueError("table must be aircraft or engine")
    records = read_table(directory / f"{table}.csv")
    if name.upper() not in records:
        raise ValueError(f"Unknown {table} {name!r}. Available: {', '.join(records)}")
    return records[name.upper()]
