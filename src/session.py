import random
from enum import Enum

from .ai import SnakeAI, reachable_area
from .food import Food
from .settings import (
    GRID_HEIGHT,
    GRID_WIDTH,
    POINTS_PER_FOOD,
    Difficulty,
    Direction,
    Point,
)
from .snake import Snake


class Status(Enum):
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    WON = "won"


class GameSession:
    def __init__(
        self,
        difficulty: Difficulty,
        ai_mode: bool = False,
        width: int = GRID_WIDTH,
        height: int = GRID_HEIGHT,
        rng: random.Random | None = None,
    ):
        if width < 4 or height < 3:
            raise ValueError("The board must be at least 4 by 3 cells")
        self.width, self.height = width, height
        self.difficulty = difficulty
        self.ai_mode = ai_mode
        self.rng = rng if rng is not None else random.Random()
        x, y = width // 2, height // 2
        self.snake = Snake([(x, y), (x - 1, y), (x - 2, y)])
        self.obstacles = self._generate_obstacles()
        self.food = Food()
        self.food.spawn(width, height, self.obstacles | set(self.snake.body), self.rng)
        self.score = 0
        self.status = Status.PLAYING
        self.reason = ""
        self.ai = SnakeAI()
        self.ai_direction: Direction | None = None
        self.refresh_ai()

    def _generate_obstacles(self) -> set[Point]:
        x, y = self.snake.head
        # Keep the starting body and first moves clear.
        protected = {
            (cx, cy) for cx in range(x - 3, x + 5) for cy in range(y - 2, y + 3)
        }
        candidates = [
            (cx, cy)
            for cy in range(self.height)
            for cx in range(self.width)
            if (cx, cy) not in protected
        ]
        self.rng.shuffle(candidates)
        obstacles: set[Point] = set()
        for cell in candidates:
            if len(obstacles) >= self.difficulty.obstacle_count:
                break
            proposed = obstacles | {cell}
            # Do not create isolated pockets into which food could spawn.
            if reachable_area(self.snake.head, proposed, self.width, self.height) == (
                self.width * self.height - len(proposed)
            ):
                obstacles.add(cell)
        return obstacles

    def refresh_ai(self) -> None:
        if self.ai_mode and self.status == Status.PLAYING:
            self.ai_direction = self.ai.choose_direction(
                self.snake, self.food.position, self.obstacles, self.width, self.height
            )

    def toggle_pause(self) -> None:
        if self.status == Status.PLAYING:
            self.status = Status.PAUSED
        elif self.status == Status.PAUSED:
            self.status = Status.PLAYING

    def step(self) -> None:
        if self.status != Status.PLAYING:
            return
        if self.ai_mode:
            if self.ai_direction is None:
                self._end("No safe moves remain.")
                return
            self.snake.request_direction(self.ai_direction)

        next_head = self.snake.next_head
        growing = next_head == self.food.position
        x, y = next_head
        if not (0 <= x < self.width and 0 <= y < self.height):
            self._end("You hit the wall.")
        elif next_head in self.obstacles:
            self._end("You hit an obstacle.")
        elif next_head in (self.snake.body if growing else self.snake.body[:-1]):
            self._end("You hit your own body.")
        else:
            self.snake.move(grow=growing)
            if growing:
                self.score += POINTS_PER_FOOD
                if (
                    self.food.spawn(
                        self.width,
                        self.height,
                        self.obstacles | set(self.snake.body),
                        self.rng,
                    )
                    is None
                ):
                    self.status = Status.WON
                    self.reason = "Every free cell is yours."
            self.refresh_ai()

    def _end(self, reason: str) -> None:
        self.status = Status.GAME_OVER
        self.reason = reason
