"""Legacy aircraft attribute names backed by the CSV catalog."""

from iaea import lookup
from iaea.catalog import DATA


class AircraftParamsComputation:
    def __init__(self, aircraft_name):
        self.aircraft_name = aircraft_name
        self.aircraft_database_path = str(DATA / "aircraft.csv")
        self.__dict__.update(lookup("aircraft", aircraft_name))
        self.fuselage_length = self.overall_length
        self.main_wing_span = self.width
        self.main_wing_aspect_ratio = self.aspect_ratio
        self.main_wing_area = self.wing_area
        self.main_wing_tc = self.ratio_of_thickness_and_chord
        self.retreat_angle = self.rectangle_angle
        self.vertical_wing_span = self.vertical_wing_width
        self.horizontal_wing_span = self.horizontal_wing_width
        self.cabin_width = self.fuselage_width
        self.Vstall = 130  # retained legacy setting in knots


class AircraftParamsView(AircraftParamsComputation):
    """Read the same dimensions in the original view API."""
