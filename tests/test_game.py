"""Exercise real Pygame events and surfaces without a desktop window."""

import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame
import pytest

from src.game import Game, View
from src.session import Status
from src.settings import Direction


@pytest.fixture
def game(tmp_path):
    instance = Game(score_path=tmp_path / "scores.json")
    yield instance
    instance.close()


def key(game, code):
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=code))


def click(game, action):
    button = next(button for button in game.buttons if button.action == action)
    game.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=button.rect.center)
    )


def test_menu_difficulty_play_and_restart(game):
    assert game.view == View.MENU
    click(game, "play")
    assert game.view == View.DIFFICULTY
    click(game, "Medium")
    assert game.view == View.GAME
    assert game.session.difficulty.name == "Medium"
    assert not game.session.ai_mode
    game.session.status = Status.GAME_OVER
    game.session.score = 30
    key(game, pygame.K_r)
    assert game.session.status == Status.PLAYING
    assert game.session.score == 0


def test_pause_freezes_game_and_resume_does_not_catch_up(game):
    game.start_round("Easy")
    key(game, pygame.K_SPACE)
    before = list(game.session.snake.body)
    game.update(30)
    assert game.session.status == Status.PAUSED
    assert game.session.snake.body == before
    click(game, "resume")
    game.update(0.001)
    assert game.session.snake.body == before
    game.update(1 / 7)
    assert game.session.snake.body != before


def test_ai_view_path_toggle_and_manual_input_ignored(game):
    click(game, "ai")
    assert game.view == View.AI
    click(game, "Hard")
    assert game.session.ai_mode
    direction = game.session.snake.direction
    key(game, pygame.K_w)
    assert game.session.snake.direction == direction
    initial = game.show_path
    key(game, pygame.K_p)
    assert game.show_path != initial


def test_ai_score_does_not_touch_human_record(game):
    game.selected_ai = True
    game.start_round("Easy")
    game.session.food.position = game.session.snake.next_head
    game.session.refresh_ai()
    game.update(1 / 7)
    assert game.session.score == 10
    assert game.highscores.get("Easy") == 0


def test_human_record_saved_when_food_is_eaten(game):
    game.start_round("Easy")
    game.session.food.position = game.session.snake.next_head
    game.update(1 / 7)
    assert game.highscores.get("Easy") == 10


def test_keyboard_navigation_and_help(game):
    key(game, pygame.K_TAB)
    key(game, pygame.K_TAB)
    key(game, pygame.K_TAB)
    key(game, pygame.K_RETURN)
    assert game.view == View.HELP
    key(game, pygame.K_ESCAPE)
    assert game.view == View.MENU


def test_focus_loss_pauses_active_game(game):
    game.start_round("Easy")
    game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert game.session.status == Status.PAUSED


@pytest.mark.parametrize(
    "code, direction",
    [
        (pygame.K_w, Direction.UP),
        (pygame.K_UP, Direction.UP),
        (pygame.K_s, Direction.DOWN),
        (pygame.K_DOWN, Direction.DOWN),
    ],
)
def test_keyboard_controls(game, code, direction):
    game.start_round("Easy")
    key(game, code)
    game.update(1 / 7)
    assert game.session.snake.direction == direction


def test_all_views_render_and_game_exits(game):
    for view in (View.MENU, View.HELP, View.AI, View.DIFFICULTY):
        game.set_view(view)
        game.draw()
    game.start_round("Hard")
    for status in Status:
        game.session.status = status
        game.rebuild_buttons()
        game.draw()
    game.handle_event(pygame.event.Event(pygame.QUIT))
    assert not game.running


@pytest.mark.parametrize("transition", ["resume", "start", "restart", "pause_resume"])
def test_run_discards_frame_time_when_entering_active_play(
    game, monkeypatch, transition
):
    game.start_round("Hard")
    if transition == "resume":
        game.activate("pause")
        events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
    elif transition == "start":
        game.set_view(View.DIFFICULTY)
        button = next(button for button in game.buttons if button.action == "Hard")
        events = [
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=button.rect.center)
        ]
    elif transition == "restart":
        game.session.status = Status.GAME_OVER
        events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)]
    else:
        events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)] * 2

    # Simulate the event-loop delay without actually waiting five seconds.
    class DelayedClock:
        def tick(self, fps):
            return 5000

    game.clock = DelayedClock()
    monkeypatch.setattr(pygame.event, "get", lambda: events)
    before = game.session.snake.head
    game.run(max_frames=1)
    assert game.session.status == Status.PLAYING
    assert game.session.snake.head == before
