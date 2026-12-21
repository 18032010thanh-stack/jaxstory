"""Episode blocking shared by the rig and the recorded footsteps."""

from dataclasses import dataclass
from math import pi, sin


@dataclass(frozen=True)
class Walk:
    start: float
    end: float
    origin: tuple
    destination: tuple
    steps: int
    floor: str
    pan: float
    swing: float = 0.23
    arms: float = 24

    def progress(self, time):
        return min(1.0, max(0.0, (time - self.start) / (self.end - self.start)))

    def distance_fraction(self, phase):
        # Accelerate and settle over the first and last part of the route.
        return phase - 0.10 * sin(2 * pi * phase)

    def placements(self, side):
        first_step = 1 if side == "Right" else 2
        yield 0.0, 0.0
        for step in range(first_step, self.steps + 1, 2):
            phase = step / self.steps
            stop = step >= self.steps - 1
            fraction = self.distance_fraction(phase)
            lead = 0.45 / self.steps
            yield phase, 1.0 if stop else min(1.0, fraction + lead)

    def footfalls(self):
        for step in range(1, self.steps + 1):
            yield self.start + (self.end - self.start) * step / self.steps


OPENING = Walk(-0.19, 0.44, (-4.45, -0.04), (-1.73, 0.12), 3, "tile", -0.42, 0.31, 33)
KAI_INTERCEPTS = Walk(0.13, 0.47, (1.58, 0.32), (0.68, 0.15), 2, "tile", 0.28, 0.20, 12)
MIA_ENTERS = Walk(3.51, 4.05, (3.0, 0.78), (1.13, -0.24), 3, "tile", 0.38)
JAX_TO_COUNTER = Walk(6.60, 7.52, (-3.85, 0.96), (-1.62, 0.24), 4, "wood", -0.35)
MIA_TO_COUNTER = Walk(6.64, 7.33, (3.62, 0.73), (1.05, 0.02), 4, "wood", 0.38, 0.20, 8)
MIA_TO_BUTTON = Walk(11.87, 12.72, (2.38, 0.49), (1.70, -0.47), 3, "wood", 0.27, 0.21, 14)
KAI_BACKS_OFF = Walk(33.67, 34.67, (-2.17, -0.02), (-3.53, 1.08), 4, "tile", -0.45)
RED_BACKS_OFF = Walk(33.77, 34.70, (2.17, -0.02), (3.51, 1.02), 4, "tile", 0.46)
KAI_RUNS = Walk(37.79, 39.63, (-2.38, 1.44), (-3.33, -4.28), 9, "tile", -0.48, 0.37, 54)
RED_RUNS = Walk(38.02, 39.82, (2.42, 1.44), (3.34, -4.18), 9, "tile", 0.46, 0.37, 54)
JAX_FOLLOWS = Walk(38.00, 39.32, (-1.87, 2.4), (-1.36, -0.13), 5, "tile", -0.20)
MIA_FOLLOWS = Walk(38.17, 39.47, (1.87, 2.4), (1.46, 0.02), 5, "tile", 0.26)

WALKS = (
    OPENING, KAI_INTERCEPTS, MIA_ENTERS, JAX_TO_COUNTER, MIA_TO_COUNTER, MIA_TO_BUTTON,
    KAI_BACKS_OFF, RED_BACKS_OFF, KAI_RUNS, RED_RUNS, JAX_FOLLOWS, MIA_FOLLOWS,
)
