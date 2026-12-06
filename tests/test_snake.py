import pytest

from src.settings import Direction
from src.snake import Snake


def test_moves_one_cell_without_growing():
    snake = Snake([(3, 2), (2, 2), (1, 2)])
    snake.move()
    assert snake.body == [(4, 2), (3, 2), (2, 2)]


def test_grows_by_retaining_tail():
    snake = Snake([(3, 2), (2, 2), (1, 2)])
    snake.move(grow=True)
    assert snake.body == [(4, 2), (3, 2), (2, 2), (1, 2)]


def test_cannot_reverse():
    snake = Snake([(3, 2), (2, 2)])
    assert not snake.request_direction(Direction.LEFT)
    snake.move()
    assert snake.head == (4, 2)


def test_only_one_turn_between_moves():
    snake = Snake([(3, 2), (2, 2)])
    assert snake.request_direction(Direction.UP)
    assert not snake.request_direction(Direction.LEFT)
    snake.move()
    assert snake.head == (3, 1)
    assert snake.request_direction(Direction.LEFT)
    snake.move()
    assert snake.head == (2, 1)


def test_same_direction_does_not_consume_turn():
    snake = Snake([(3, 2), (2, 2)])
    assert not snake.request_direction(Direction.RIGHT)
    assert snake.request_direction(Direction.DOWN)


@pytest.mark.parametrize(
    "direction, expected",
    [
        (Direction.UP, (3, 1)),
        (Direction.DOWN, (3, 3)),
        (Direction.RIGHT, (4, 2)),
    ],
)
def test_direction_vectors(direction, expected):
    snake = Snake([(3, 2), (2, 2)])
    snake.request_direction(direction)
    snake.move()
    assert snake.head == expected
