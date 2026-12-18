"""A bounded design variable with reversible freezing and normalization."""

from math import isfinite


class DesignVariable:
    def __init__(self, name):
        self.name = name
        self.val = None
        self.norm_val = None
        self._limits = [None, None]
        self.fix = False

    @property
    def bound(self):
        return [self.val, self.val] if self.fix else self._limits.copy()

    def set_bound(self, bounds):
        low, high = bounds
        if not (isfinite(low) and isfinite(high)) or low > high:
            raise ValueError(f"Invalid bounds for {self.name}")
        self._limits = [low, high]
        self.norm_val = None

    def set_val(self, val):
        if not isfinite(val) or (self.fix and val != self.val):
            raise ValueError(f"Invalid value for {self.name}")
        self.val, self.norm_val = val, None

    def set_norm_val(self, norm_val):
        if not 0 <= norm_val <= 1:
            raise ValueError("Normalized values must be in [0, 1]")
        self.norm_val = norm_val

    def normalize(self):
        low, high = self.bound
        if low is None or self.val is None or not low <= self.val <= high:
            raise ValueError(f"Set a value within bounds for {self.name}")
        self.norm_val = (self.val - low) / (high - low) if high != low else 0.0
        return self.norm_val

    def denormalize(self):
        low, high = self.bound
        if low is None or self.norm_val is None:
            raise ValueError(f"Set bounds and normalized value for {self.name}")
        self.val = low + self.norm_val * (high - low)
        return self.val

    def fixed(self, fix_flag):
        if fix_flag and self.val is None:
            raise ValueError("Set a value before fixing it")
        self.fix = bool(fix_flag)
        self.norm_val = None
