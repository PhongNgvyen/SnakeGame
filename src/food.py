import random
from dataclasses import dataclass
from typing import Collection

from .settings import Point


@dataclass
class Food:
    position: Point | None = None

    def spawn(
        self, width: int, height: int, occupied: Collection[Point], rng: random.Random
    ) -> Point | None:
        blocked = set(occupied)
        available = [
            (x, y) for y in range(height) for x in range(width) if (x, y) not in blocked
        ]
        self.position = rng.choice(available) if available else None
        return self.position
