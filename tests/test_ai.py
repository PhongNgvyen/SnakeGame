from src.ai import SnakeAI, bfs
from src.settings import Direction
from src.snake import Snake


def test_bfs_finds_shortest_path():
    result = bfs((0, 0), (3, 2), set(), 4, 4)
    assert result.path is not None
    assert len(result.path) == 5
    assert result.path[-1] == (3, 2)
    assert 1 <= result.explored <= 16


def test_bfs_routes_around_wall():
    blocked = {(1, 0), (1, 1), (1, 2)}
    result = bfs((0, 0), (2, 0), blocked, 4, 4)
    assert len(result.path) == 8
    assert not set(result.path) & blocked
    previous = (0, 0)
    for cell in result.path:
        assert abs(previous[0] - cell[0]) + abs(previous[1] - cell[1]) == 1
        previous = cell


def test_bfs_unreachable():
    result = bfs((0, 0), (2, 2), {(1, 0), (0, 1)}, 3, 3)
    assert result.path is None
    assert result.explored == 1


def test_bfs_already_at_goal():
    assert bfs((1, 1), (1, 1), set(), 3, 3).path == []


def test_bfs_blocked_goal():
    assert bfs((0, 0), (1, 1), {(1, 1)}, 2, 2).path is None


def test_ai_heads_for_food_without_reversing():
    snake = Snake([(2, 2), (1, 2), (0, 2)])
    ai = SnakeAI()
    assert ai.choose_direction(snake, (2, 0), set(), 5, 5) == Direction.UP
    assert len(ai.path) == 2
    assert ai.explored > 0


def test_ai_fallback_when_food_is_unreachable():
    snake = Snake([(1, 1), (0, 1)])
    ai = SnakeAI()
    obstacles = {(2, 3), (3, 2)}
    direction = ai.choose_direction(snake, (3, 3), obstacles, 4, 4)
    assert direction is not None
    dx, dy = direction.value
    assert (1 + dx, 1 + dy) not in obstacles | {(0, 1)}
    assert ai.path == []
    assert ai.strategy == "Space fallback"


def test_ai_can_enter_vacating_tail():
    snake = Snake([(1, 1), (1, 2), (0, 2), (0, 1)], Direction.UP)
    ai = SnakeAI()
    assert ai.choose_direction(snake, (2, 2), {(1, 0), (2, 1)}, 3, 3) == Direction.LEFT


def test_ai_reports_no_safe_move():
    snake = Snake([(0, 0), (1, 0)], Direction.LEFT)
    ai = SnakeAI()
    assert ai.choose_direction(snake, (2, 2), {(0, 1)}, 3, 3) is None
    assert ai.strategy == "No safe move"


def test_search_has_no_graphics_dependency():
    import subprocess
    import sys

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; import src.ai; assert 'pygame' not in sys.modules",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
