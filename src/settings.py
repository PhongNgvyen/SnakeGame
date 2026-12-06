from dataclasses import dataclass
from enum import Enum
from pathlib import Path

Point = tuple[int, int]


class Direction(Enum):
    UP = (0, -1)
    RIGHT = (1, 0)
    DOWN = (0, 1)
    LEFT = (-1, 0)

    @property
    def opposite(self) -> "Direction":
        dx, dy = self.value
        return Direction((-dx, -dy))


@dataclass(frozen=True)
class Difficulty:
    name: str
    speed: int
    obstacle_count: int
    description: str


DIFFICULTIES = {
    "Easy": Difficulty("Easy", 7, 0, "Find your rhythm. An open field, a gentle pace."),
    "Medium": Difficulty(
        "Medium", 11, 18, "Think a step ahead. A faster pace and obstacles."
    ),
    "Hard": Difficulty(
        "Hard", 16, 38, "Stay sharp. High speed, less room for mistakes."
    ),
}
GRID_WIDTH = GRID_HEIGHT = 24
CELL_SIZE = 26
BOARD_ORIGIN = (40, 124)
WINDOW_SIZE = (1100, 800)
FPS = 60
POINTS_PER_FOOD = 10
SCORE_PATH = Path(__file__).resolve().parent.parent / "data" / "highscores.json"

BACKGROUND = (10, 14, 21)
PANEL = (18, 25, 35)
BOARD = (12, 19, 27)
GRID = (23, 33, 43)
BORDER = (37, 49, 62)
TEXT = (235, 243, 244)
MUTED = (139, 158, 171)
GREEN = (153, 249, 103)
SNAKE_GREEN = (89, 205, 103)
FOOD_COLOR = (255, 120, 128)
BLUE = (107, 182, 255)
