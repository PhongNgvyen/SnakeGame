from enum import Enum
from pathlib import Path

import pygame

from . import settings as s
from .highscore import HighScoreManager
from .session import GameSession, Status
from .ui import UI, Button, draw_board


class View(Enum):
    MENU = "menu"
    DIFFICULTY = "difficulty"
    AI = "ai"
    HELP = "help"
    GAME = "game"


KEY_DIRECTIONS = {
    pygame.K_UP: s.Direction.UP,
    pygame.K_w: s.Direction.UP,
    pygame.K_RIGHT: s.Direction.RIGHT,
    pygame.K_d: s.Direction.RIGHT,
    pygame.K_DOWN: s.Direction.DOWN,
    pygame.K_s: s.Direction.DOWN,
    pygame.K_LEFT: s.Direction.LEFT,
    pygame.K_a: s.Direction.LEFT,
}


class Game:
    def __init__(self, score_path: Path = s.SCORE_PATH):
        pygame.display.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode(s.WINDOW_SIZE)
        pygame.display.set_caption("Snake / Pathfinder")
        icon = pygame.Surface((32, 32))
        icon.fill(s.BACKGROUND)
        pygame.draw.lines(
            icon, s.GREEN, False, [(6, 25), (22, 25), (22, 9), (10, 9)], 7
        )
        pygame.display.set_icon(icon)
        self.ui = UI(self.screen)
        self.clock = pygame.time.Clock()
        self.highscores = HighScoreManager(score_path)
        self.session: GameSession | None = None
        self.view = View.MENU
        self.selected_ai = False
        self.show_path = True
        self.running = True
        self.accumulator = 0.0
        self._reset_frame_time = True
        self.focus_index = -1
        self.buttons: list[Button] = []
        self.rebuild_buttons()

    def set_view(self, view: View) -> None:
        self.view = view
        self.accumulator = 0.0
        self._reset_frame_time = True
        self.rebuild_buttons()

    def start_round(self, difficulty: str) -> None:
        self.session = GameSession(s.DIFFICULTIES[difficulty], ai_mode=self.selected_ai)
        self.set_view(View.GAME)

    def rebuild_buttons(self) -> None:
        self.focus_index = -1
        self.buttons = []

        def add(rect, label, action, primary=False, detail=""):
            self.buttons.append(
                Button(pygame.Rect(rect), label, action, primary, detail)
            )

        if self.view == View.MENU:
            for index, (label, action) in enumerate(
                [
                    ("Play", "play"),
                    ("AI Mode", "ai"),
                    ("How to Play", "help"),
                    ("Quit", "quit"),
                ]
            ):
                add((56, 382 + index * 68, 362, 54), label, action, index == 0)
        elif self.view in (View.DIFFICULTY, View.AI):
            for index, difficulty in enumerate(s.DIFFICULTIES.values()):
                detail = f"{difficulty.speed} moves / sec   /   {difficulty.obstacle_count} obstacles"
                add(
                    (56, 260 + index * 118, 520, 96),
                    difficulty.name,
                    difficulty.name,
                    detail=detail,
                )
            add((56, 670, 180, 48), "Back", "back")
        elif self.view == View.HELP:
            add((56, 700, 210, 50), "Back to menu", "back")
        elif self.view == View.GAME and self.session is not None:
            status = self.session.status
            if status == Status.PLAYING:
                add((704, 640, 348, 48), "Pause  /  Space", "pause")
                add((704, 700, 348, 48), "Main menu", "back")
            elif status == Status.PAUSED:
                add((340, 438, 420, 46), "Resume", "resume", True)
                add((340, 494, 420, 46), "Restart", "restart")
                add((340, 550, 420, 46), "Main menu", "back")
            else:
                add((340, 474, 420, 48), "Play again  /  R", "restart", True)
                add((340, 536, 420, 48), "Main menu", "back")

    def activate(self, action: str) -> None:
        if action == "play":
            self.selected_ai = False
            self.set_view(View.DIFFICULTY)
        elif action == "ai":
            self.selected_ai = True
            self.set_view(View.AI)
        elif action == "help":
            self.set_view(View.HELP)
        elif action == "back":
            self.set_view(View.MENU)
        elif action == "quit":
            self.running = False
        elif action in s.DIFFICULTIES:
            self.start_round(action)
        elif action in ("pause", "resume") and self.session is not None:
            self.session.toggle_pause()
            self.accumulator = 0.0
            self._reset_frame_time = True
            self.rebuild_buttons()
        elif action == "restart" and self.session is not None:
            self.start_round(self.session.difficulty.name)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.WINDOWFOCUSLOST:
            if self.view == View.GAME and self.session.status == Status.PLAYING:
                self.activate("pause")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.rect.collidepoint(event.pos):
                    self.activate(button.action)
                    break
        elif event.type == pygame.KEYDOWN:
            code = event.key
            if code == pygame.K_ESCAPE:
                if self.view == View.GAME and self.session.status in (
                    Status.PLAYING,
                    Status.PAUSED,
                ):
                    self.activate("pause")
                elif self.view != View.MENU:
                    self.activate("back")
            elif code == pygame.K_TAB:
                if self.buttons:
                    self.focus_index = (self.focus_index + 1) % len(self.buttons)
            elif code in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.buttons:
                    self.activate(self.buttons[max(0, self.focus_index)].action)
            elif self.view == View.GAME and self.session is not None:
                if code == pygame.K_p and self.session.ai_mode:
                    self.show_path = not self.show_path
                elif code == pygame.K_SPACE and self.session.status in (
                    Status.PLAYING,
                    Status.PAUSED,
                ):
                    self.activate("pause")
                elif code == pygame.K_r and self.session.status != Status.PLAYING:
                    self.activate("restart")
                elif (
                    code in KEY_DIRECTIONS
                    and not self.session.ai_mode
                    and self.session.status == Status.PLAYING
                ):
                    self.session.snake.request_direction(KEY_DIRECTIONS[code])
            elif code in (pygame.K_UP, pygame.K_DOWN) and self.buttons:
                offset = -1 if code == pygame.K_UP else 1
                self.focus_index = (self.focus_index + offset) % len(self.buttons)

    def update(self, seconds: float) -> None:
        if self.view != View.GAME or self.session.status != Status.PLAYING:
            self.accumulator = 0.0
            return
        # Limit catch-up moves after a window stall.
        self.accumulator += min(max(seconds, 0.0), 0.25)
        interval = 1.0 / self.session.difficulty.speed
        while self.accumulator >= interval:
            self.accumulator -= interval
            old_score = self.session.score
            self.session.step()
            if self.session.score != old_score:
                self.highscores.update(
                    self.session.difficulty.name,
                    self.session.score,
                    ai_mode=self.session.ai_mode,
                )
            if self.session.status != Status.PLAYING:
                self.accumulator = 0.0
                self.rebuild_buttons()
                break

    def _header(self, context: str) -> None:
        self.ui.text("SNAKE", (40, 30), 26, s.GREEN, True)
        self.ui.text("/  PATHFINDER", (139, 37), 15, s.MUTED, True)
        self.ui.text(context, (704, 38), 14, s.MUTED, True)
        pygame.draw.line(self.screen, s.BORDER, (40, 86), (1060, 86))

    def _draw_menu(self) -> None:
        ui = self.ui
        self._header("A CLASSIC GAME. A NEW PERSPECTIVE.")
        ui.pill("PLAY  /  EXPLORE  /  UNDERSTAND", (56, 134))
        ui.text("One grid.", (52, 184), 62, s.TEXT, True)
        ui.text("Endless moves.", (52, 254), 53, s.GREEN, True)
        ui.text(
            "Follow your instincts. Or follow the algorithm.", (56, 332), 18, s.MUTED
        )
        ui.panel((536, 132, 524, 556))
        ui.text("THE NEXT MOVE IS YOURS", (562, 154), 13, s.MUTED, True)
        body = [
            (12, 8),
            (11, 8),
            (10, 8),
            (9, 8),
            (8, 8),
            (8, 9),
            (8, 10),
            (8, 11),
            (7, 11),
            (6, 11),
            (5, 11),
            (5, 10),
            (5, 9),
        ]
        path = [(13, 8), (14, 8), (15, 8), (15, 7), (15, 6), (15, 5)]
        draw_board(
            ui,
            pygame.Rect(578, 200, 440, 440),
            20,
            20,
            body,
            s.Direction.RIGHT,
            (15, 5),
            {(4, 4), (5, 4), (15, 13), (15, 14)},
            path,
        )
        ui.text("01  /  PLAYER", (56, 730), 13, s.MUTED, True)
        ui.text("02  /  BREADTH-FIRST SEARCH", (260, 730), 13, s.MUTED, True)
        ui.text("Built with Python + Pygame", (810, 737), 14, s.MUTED)

    def _draw_difficulty(self) -> None:
        ui = self.ui
        ai = self.view == View.AI
        self._header("AI MODE  /  BFS" if ai else "PLAYER MODE")
        ui.pill(
            "AUTOPILOT" if ai else "YOUR NEXT CHALLENGE",
            (56, 124),
            s.BLUE if ai else s.GREEN,
        )
        ui.text(
            "Watch it think." if ai else "Choose your pace.",
            (52, 165),
            48,
            s.TEXT,
            True,
        )
        ui.text("Select a difficulty to start.", (56, 227), 18, s.MUTED)
        ui.panel((620, 260, 432, 332))
        ui.text(
            "BREADTH-FIRST SEARCH" if ai else "SMALL RULES. BIG CHALLENGE.",
            (648, 286),
            19,
            s.BLUE if ai else s.GREEN,
            True,
        )
        description = (
            "BFS explores the grid one layer at a time to find the shortest available route to food. "
            "Watch the blue trail change after every move."
            if ai
            else "Collect food, grow your snake and keep moving. Each difficulty has its own personal best. "
            "Obstacles leave a clear starting area and a connected field."
        )
        y = ui.paragraph(description, (648, 334), 368, 19)
        ui.paragraph(
            "P toggles the route. AI scores never change your personal best. "
            "A shortest path is no guarantee of survival."
            if ai
            else "Arrow keys or WASD to move. Space or Esc to pause. "
            "You cannot turn straight back into yourself.",
            (648, y + 22),
            368,
            17,
        )
        ui.text("TAB + ENTER TO SELECT  /  ESC TO GO BACK", (620, 694), 13, s.MUTED)

    def _draw_help(self) -> None:
        ui = self.ui
        self._header("HOW TO PLAY")
        ui.text("Keep moving. Think ahead.", (52, 124), 46, s.TEXT, True)
        ui.text(
            "Eat the coral food. Fill the field. Make every turn count.",
            (56, 192),
            19,
            s.MUTED,
        )
        instructions = [
            (
                "01",
                "Take control",
                "Use arrow keys or WASD. One turn is accepted per move; reversing direction is blocked.",
            ),
            (
                "02",
                "Find your rhythm",
                "Food adds 10 points and one body cell. Walls, obstacles and your own body end the round.",
            ),
            (
                "03",
                "Take a breath",
                "Space or Esc pauses and resumes. Switching away from the window also pauses the game.",
            ),
            (
                "04",
                "Meet the algorithm",
                "AI Mode plays automatically. P shows or hides its route. R restarts after a round or while paused.",
            ),
        ]
        for index, (number, title, description) in enumerate(instructions):
            x = 56 + (index % 2) * 512
            y = 260 + (index // 2) * 198
            ui.panel((x, y, 484, 174))
            ui.text(number, (x + 22, y + 20), 16, s.GREEN, True)
            ui.text(title, (x + 64, y + 16), 23, s.TEXT, True)
            ui.paragraph(description, (x + 22, y + 64), 438, 18)
        ui.text("Mouse or Tab + Enter works in every menu.", (320, 716), 17, s.MUTED)

    def _draw_game(self) -> None:
        ui = self.ui
        game = self.session
        mode = "AI MODE / BFS" if game.ai_mode else "PLAYER MODE"
        self._header(mode)
        draw_board(
            ui,
            pygame.Rect(
                *s.BOARD_ORIGIN, s.GRID_WIDTH * s.CELL_SIZE, s.GRID_HEIGHT * s.CELL_SIZE
            ),
            game.width,
            game.height,
            game.snake.body,
            game.snake.direction,
            game.food.position,
            game.obstacles,
            game.ai.path if game.ai_mode and self.show_path else [],
        )
        ui.panel((698, 118, 360, 178))
        ui.text("SCORE", (722, 138), 13, s.MUTED, True)
        ui.text(f"{game.score:03d}", (718, 160), 60, s.GREEN, True)
        ui.text("PERSONAL BEST", (722, 252), 13, s.MUTED, True)
        ui.text(
            str(self.highscores.get(game.difficulty.name)), (938, 246), 23, s.TEXT, True
        )
        ui.pill(game.difficulty.name.upper(), (704, 318))
        ui.pill(
            "AUTOPILOT" if game.ai_mode else "PLAYER",
            (818, 318),
            s.BLUE if game.ai_mode else s.GREEN,
        )
        ui.panel((698, 366, 360, 178))
        ui.text(
            "BFS  /  LIVE SEARCH" if game.ai_mode else "ROUND DETAILS",
            (722, 385),
            16,
            s.BLUE if game.ai_mode else s.TEXT,
            True,
        )
        details = (
            [
                ("Route length", str(len(game.ai.path))),
                ("Cells explored", str(game.ai.explored)),
                ("Strategy", game.ai.strategy),
            ]
            if game.ai_mode
            else [
                ("Length", str(len(game.snake.body))),
                ("Food collected", str(game.score // s.POINTS_PER_FOOD)),
                ("Speed", f"{game.difficulty.speed} moves / sec"),
            ]
        )
        for index, (label, value) in enumerate(details):
            y = 425 + index * 33
            ui.text(label, (722, y), 16, s.MUTED)
            width = ui.font(16, True).size(value)[0]
            ui.text(value, (1034 - width, y), 16, s.TEXT, True)
        ui.text(
            "P  /  ROUTE " + ("ON" if self.show_path else "OFF")
            if game.ai_mode
            else "ARROWS / WASD  /  MOVE",
            (704, 568),
            14,
            s.MUTED,
            True,
        )
        ui.text("SPACE / ESC  /  PAUSE", (704, 597), 14, s.MUTED)
        ui.text("24 x 24  /  MAKE EVERY CELL COUNT", (40, 770), 12, s.MUTED)
        if self.highscores.last_error:
            ui.text(
                "Scores: file unavailable or invalid; see README.",
                (704, 764),
                12,
                s.FOOD_COLOR,
            )
        if game.status != Status.PLAYING:
            self._draw_overlay()

    def _draw_overlay(self) -> None:
        ui = self.ui
        game = self.session
        shade = pygame.Surface(s.WINDOW_SIZE, pygame.SRCALPHA)
        shade.fill((5, 9, 15, 210))
        self.screen.blit(shade, (0, 0))
        ui.panel((300, 204, 500, 416))
        paused = game.status == Status.PAUSED
        won = game.status == Status.WON
        ui.text(
            "TAKE YOUR TIME"
            if paused
            else "FIELD COMPLETE"
            if won
            else "ONE MORE ROUND?",
            (550, 244),
            13,
            s.GREEN,
            True,
            center=True,
        )
        ui.text(
            "Paused" if paused else "You won!" if won else "Game over",
            (550, 295),
            46,
            s.TEXT,
            True,
            center=True,
        )
        if paused:
            ui.text("Your next move can wait.", (550, 360), 19, s.MUTED, center=True)
        else:
            ui.text(game.reason, (550, 352), 18, s.MUTED, center=True)
            ui.text(
                f"{game.score} points  /  {game.difficulty.name}  /  "
                + ("AI" if game.ai_mode else "Player"),
                (550, 403),
                22,
                s.GREEN,
                True,
                center=True,
            )

    def draw(self) -> None:
        self.screen.fill(s.BACKGROUND)
        if self.view == View.MENU:
            self._draw_menu()
        elif self.view in (View.DIFFICULTY, View.AI):
            self._draw_difficulty()
        elif self.view == View.HELP:
            self._draw_help()
        elif self.view == View.GAME:
            self._draw_game()
        for index, button in enumerate(self.buttons):
            button.draw(self.ui, focused=index == self.focus_index)

    def run(self, max_frames: int | None = None) -> None:
        frames = 0
        try:
            while self.running:
                seconds = self.clock.tick(s.FPS) / 1000.0
                for event in pygame.event.get():
                    self.handle_event(event)
                if not self.running:
                    break
                # Discard time spent in a menu or pause before these events.
                if self._reset_frame_time:
                    seconds = 0.0
                    self._reset_frame_time = False
                self.update(seconds)
                self.draw()
                pygame.display.flip()
                frames += 1
                if max_frames is not None and frames >= max_frames:
                    break
        finally:
            self.close()

    def close(self) -> None:
        pygame.quit()
