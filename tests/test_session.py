import random

import pytest

from src.ai import reachable_area
from src.session import GameSession, Status
from src.settings import DIFFICULTIES, Direction
from src.snake import Snake


def session(difficulty="Easy", **kwargs):
    return GameSession(DIFFICULTIES[difficulty], rng=random.Random(9), **kwargs)


def test_wall_collision_ends_game():
    game = session()
    game.snake = Snake([(23, 4), (22, 4), (21, 4)])
    game.step()
    assert game.status == Status.GAME_OVER
    assert game.reason == "You hit the wall."


def test_body_collision_ends_game():
    game = session()
    game.snake = Snake([(2, 2), (2, 3), (3, 3), (3, 2), (3, 1)])
    game.step()
    assert game.status == Status.GAME_OVER
    assert game.reason == "You hit your own body."


def test_obstacle_collision_ends_game():
    game = session()
    game.obstacles = {game.snake.next_head}
    game.step()
    assert game.status == Status.GAME_OVER
    assert game.reason == "You hit an obstacle."


def test_vacating_tail_is_a_legal_move():
    game = session()
    game.snake = Snake([(1, 1), (1, 2), (0, 2), (0, 1)], Direction.LEFT)
    game.food.position = (5, 5)
    game.step()
    assert game.status == Status.PLAYING
    assert game.snake.head == (0, 1)


def test_eating_grows_and_increments_score():
    game = session()
    game.food.position = game.snake.next_head
    game.step()
    assert len(game.snake.body) == 4
    assert game.score == 10
    assert game.food.position not in game.snake.body
    assert game.food.position not in game.obstacles


def test_pause_and_resume():
    game = session()
    before = list(game.snake.body)
    game.toggle_pause()
    game.step()
    assert game.status == Status.PAUSED
    assert game.snake.body == before
    game.toggle_pause()
    game.step()
    assert game.status == Status.PLAYING
    assert game.snake.body != before


def test_full_board_is_a_win():
    game = session(width=4, height=3)
    game.snake = Snake(
        [
            (2, 0),
            (1, 0),
            (0, 0),
            (0, 1),
            (1, 1),
            (2, 1),
            (3, 1),
            (3, 2),
            (2, 2),
            (1, 2),
            (0, 2),
        ]
    )
    game.food.position = (3, 0)
    game.step()
    assert game.status == Status.WON
    assert game.food.position is None
    assert len(game.snake.body) == 12
    assert game.score == 10
    game.step()
    assert len(game.snake.body) == 12


@pytest.mark.parametrize("difficulty", list(DIFFICULTIES))
def test_obstacles_preserve_spawn_corridor_and_connected_field(difficulty):
    for seed in range(10):
        game = GameSession(DIFFICULTIES[difficulty], rng=random.Random(seed))
        x, y = game.snake.head
        assert len(game.obstacles) == DIFFICULTIES[difficulty].obstacle_count
        assert all((x + offset, y) not in game.obstacles for offset in range(1, 5))
        assert not game.obstacles.intersection(game.snake.body)
        assert reachable_area(game.snake.head, game.obstacles, 24, 24) == 576 - len(
            game.obstacles
        )


def test_ai_automatically_moves_and_refreshes_path():
    game = session(ai_mode=True)
    before = game.snake.head
    game.step()
    assert game.snake.head != before
    if game.ai.path:
        target = game.ai.path[0]
        assert (
            abs(target[0] - game.snake.head[0]) + abs(target[1] - game.snake.head[1])
            == 1
        )


def test_ai_ends_when_trapped():
    game = session(ai_mode=True)
    game.snake = Snake([(0, 0), (1, 0)], Direction.LEFT)
    game.obstacles = {(0, 1)}
    game.refresh_ai()
    game.step()
    assert game.status == Status.GAME_OVER
    assert game.reason == "No safe moves remain."


def test_new_session_resets_score_and_state():
    old = session("Hard")
    old.score = 90
    old.status = Status.GAME_OVER
    new = session("Hard")
    assert new.score == 0
    assert new.status == Status.PLAYING
    assert len(new.snake.body) == 3
