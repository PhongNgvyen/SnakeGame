from collections import deque
from dataclasses import dataclass

from .settings import Direction, Point
from .snake import Snake


def neighbors(cell: Point, width: int, height: int):
    for direction in Direction:
        dx, dy = direction.value
        candidate = cell[0] + dx, cell[1] + dy
        if 0 <= candidate[0] < width and 0 <= candidate[1] < height:
            yield candidate


@dataclass
class SearchResult:
    # None means unreachable; [] means that the start already is the goal.
    path: list[Point] | None
    explored: int


def bfs(
    start: Point, goal: Point, blocked: set[Point], width: int, height: int
) -> SearchResult:
    """Return a shortest path excluding start, including goal.

    Every edge costs one move. The FIFO queue explores all cells at distance
    one before distance two, which is why the first discovered route is shortest.
    The search treats the supplied body cells as stationary for this one search.
    """
    if not all(0 <= x < width and 0 <= y < height for x, y in (start, goal)):
        return SearchResult(None, 0)
    if goal in blocked:
        return SearchResult(None, 0)
    queue = deque([start])
    # This dictionary both marks visited cells and remembers the route back.
    parents: dict[Point, Point | None] = {start: None}
    explored = 0
    while queue:
        current = queue.popleft()
        explored += 1
        if current == goal:
            path = []
            while current != start:
                path.append(current)
                current = parents[current]
            path.reverse()
            return SearchResult(path, explored)
        for candidate in neighbors(current, width, height):
            if candidate not in blocked and candidate not in parents:
                parents[candidate] = current
                queue.append(candidate)
    return SearchResult(None, explored)


def reachable_area(start: Point, blocked: set[Point], width: int, height: int) -> int:
    """Flood fill estimates how much room a fallback move leaves available."""
    visited = {start}
    queue = deque([start])
    while queue:
        for cell in neighbors(queue.popleft(), width, height):
            if cell not in blocked and cell not in visited:
                visited.add(cell)
                queue.append(cell)
    return len(visited)


class SnakeAI:
    def __init__(self):
        self.path: list[Point] = []
        self.explored = 0
        self.strategy = "Ready"

    def choose_direction(
        self,
        snake: Snake,
        food: Point | None,
        obstacles: set[Point],
        width: int,
        height: int,
    ) -> Direction | None:
        self.path = []
        self.explored = 0
        if food is not None:
            # Block the current body; each move changes it, so recalculate the route.
            result = bfs(
                snake.head, food, obstacles | set(snake.body[1:]), width, height
            )
            self.explored = result.explored
            if result.path:
                cell = result.path[0]
                direction = Direction(
                    (cell[0] - snake.head[0], cell[1] - snake.head[1])
                )
                if direction != snake.direction.opposite:
                    self.path = result.path
                    self.strategy = "Shortest path"
                    return direction

        # No food route: simulate each legal immediate move and prefer the one
        # with most reachable space. The tail vacates its cell unless we eat.
        # This is a local heuristic, not a proof of long-term survival.
        choices = []
        for direction in Direction:
            if direction == snake.direction.opposite:
                continue
            dx, dy = direction.value
            cell = snake.head[0] + dx, snake.head[1] + dy
            growing = cell == food
            remaining = snake.body if growing else snake.body[:-1]
            if (
                not (0 <= cell[0] < width and 0 <= cell[1] < height)
                or cell in obstacles
                or cell in remaining
            ):
                continue
            area = reachable_area(cell, obstacles | set(remaining), width, height)
            choices.append((area, direction))
        if not choices:
            self.strategy = "No safe move"
            return None
        self.strategy = "Space fallback"
        return max(choices, key=lambda choice: choice[0])[1]
