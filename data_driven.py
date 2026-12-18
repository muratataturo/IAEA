"""Edit a working copy of the original two CSV catalogs using named options."""

import argparse
import csv
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

from iaea.catalog import DATA, lookup, read_table


def replace_database(name, data, path):
    path = Path(path)
    records = read_table(path)
    columns = list(next(iter(records.values())))
    name = name.strip().upper()
    if not name or not name[0].isalnum() or len(data) != len(columns):
        raise ValueError("Invalid row name or length")
    row = dict(zip(columns, data, strict=True))
    for key, value in row.items():
        if key != "fuel_type" and not isfinite(float(value)):
            raise ValueError(f"Invalid {key}")
    records[name] = row
    with NamedTemporaryFile(
        mode="w", dir=path.parent, newline="", encoding="utf-8", delete=False
    ) as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["", *columns])
        for key, values in records.items():
            writer.writerow([key, *values.values()])
    Path(stream.name).replace(path)


def construct_aircraft_data(args):
    return args.aircraft_name, [getattr(args, k) for k in lookup("aircraft", "A320")]


def construct_engine_data(args):
    return args.engine_name, [getattr(args, k) for k in lookup("engine", "CFM56")]


class DataDriven:
    def __init__(self, args):
        directory = Path(getattr(args, "directory", DATA))
        self.aircraft_data_path = directory / "aircraft.csv"
        self.engine_data_path = directory / "engine.csv"
        self.aircraft_columns = ["aircraft_name", *lookup("aircraft", "A320")]
        self.engine_columns = ["engine_name", *lookup("engine", "CFM56")]
        replace_database(*construct_aircraft_data(args), self.aircraft_data_path)
        replace_database(*construct_engine_data(args), self.engine_data_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True, help="copy of DataBase to edit")
    for table, key in (("aircraft", "A320"), ("engine", "CFM56")):
        parser.add_argument(f"--{table}_name", required=True)
        for field, default in lookup(table, key).items():
            parser.add_argument("--" + field, default=default, type=type(default))
    DataDriven(parser.parse_args())


if __name__ == "__main__":
    main()
