from dataclasses import dataclass

import pygame

from . import settings as s


class UI:
    def __init__(self, surface: pygame.Surface):
        self.surface = surface
        self._fonts: dict[tuple[int, bool], pygame.font.Font] = {}

    def font(self, size: int, bold: bool = False) -> pygame.font.Font:
        key = size, bold
        if key not in self._fonts:
            self._fonts[key] = pygame.font.SysFont(
                "segoeui,dejavusans,arial", size, bold=bold
            )
        return self._fonts[key]

    def text(
        self,
        value: str,
        position: tuple[int, int],
        size: int = 20,
        color: tuple = s.TEXT,
        bold: bool = False,
        center: bool = False,
    ) -> None:
        image = self.font(size, bold).render(value, True, color)
        rect = (
            image.get_rect(center=position)
            if center
            else image.get_rect(topleft=position)
        )
        self.surface.blit(image, rect)

    def paragraph(
        self,
        value: str,
        position: tuple[int, int],
        width: int,
        size: int = 18,
        color: tuple = s.MUTED,
        spacing: int = 8,
    ) -> int:
        x, y = position
        line = ""
        for word in value.split():
            candidate = f"{line} {word}".strip()
            if line and self.font(size).size(candidate)[0] > width:
                self.text(line, (x, y), size, color)
                y += size + spacing
                line = word
            else:
                line = candidate
        if line:
            self.text(line, (x, y), size, color)
            y += size + spacing
        return y

    def panel(self, rect, color: tuple = s.PANEL, radius: int = 18) -> None:
        pygame.draw.rect(self.surface, color, rect, border_radius=radius)
        pygame.draw.rect(self.surface, s.BORDER, rect, width=1, border_radius=radius)

    def pill(
        self, label: str, position: tuple[int, int], color: tuple = s.GREEN
    ) -> None:
        width = self.font(13, True).size(label)[0] + 26
        rect = pygame.Rect(*position, width, 28)
        pygame.draw.rect(self.surface, s.PANEL, rect, border_radius=14)
        pygame.draw.rect(self.surface, color, rect, width=1, border_radius=14)
        self.text(label, rect.center, 13, color, True, center=True)


@dataclass
class Button:
    rect: pygame.Rect
    label: str
    action: str
    primary: bool = False
    detail: str = ""

    def draw(self, ui: UI, focused: bool = False) -> None:
        hovered = self.rect.collidepoint(pygame.mouse.get_pos()) or focused
        background = (
            (180, 255, 139)
            if self.primary and hovered
            else s.GREEN
            if self.primary
            else ((31, 44, 54) if hovered else s.PANEL)
        )
        foreground = s.BACKGROUND if self.primary else s.TEXT
        pygame.draw.rect(ui.surface, background, self.rect, border_radius=12)
        if not self.primary:
            pygame.draw.rect(
                ui.surface,
                s.GREEN if hovered else s.BORDER,
                self.rect,
                width=1,
                border_radius=12,
            )
        if self.detail:
            ui.text(
                self.label, (self.rect.x + 22, self.rect.y + 16), 24, foreground, True
            )
            ui.text(self.detail, (self.rect.x + 22, self.rect.y + 53), 16, s.MUTED)
            ui.text(">", (self.rect.right - 40, self.rect.y + 30), 24, s.GREEN)
        else:
            ui.text(self.label, self.rect.center, 18, foreground, True, center=True)


def draw_board(
    ui: UI,
    rect: pygame.Rect,
    width: int,
    height: int,
    body: list[s.Point],
    direction: s.Direction,
    food: s.Point | None,
    obstacles: set[s.Point],
    path: list[s.Point],
) -> None:
    """Use cell coordinates for logic; convert to pixels only at this boundary."""
    cell = rect.width // width
    ui.panel(rect.inflate(12, 12), s.BOARD, radius=12)
    pygame.draw.rect(ui.surface, s.BOARD, rect)
    for x in range(width + 1):
        pygame.draw.line(
            ui.surface,
            s.GRID,
            (rect.x + x * cell, rect.y),
            (rect.x + x * cell, rect.bottom),
        )
    for y in range(height + 1):
        pygame.draw.line(
            ui.surface,
            s.GRID,
            (rect.x, rect.y + y * cell),
            (rect.right, rect.y + y * cell),
        )

    def center(point):
        return rect.x + point[0] * cell + cell // 2, rect.y + point[
            1
        ] * cell + cell // 2

    if path:
        points = [center(body[0])] + [center(point) for point in path]
        pygame.draw.lines(ui.surface, (34, 70, 99), False, points, max(2, cell // 9))
        for point in path:
            pygame.draw.circle(
                ui.surface, (54, 104, 145), center(point), max(2, cell // 8)
            )

    for x, y in obstacles:
        tile = pygame.Rect(
            rect.x + x * cell + 3, rect.y + y * cell + 3, cell - 6, cell - 6
        )
        pygame.draw.rect(ui.surface, (53, 65, 80), tile, border_radius=4)
        pygame.draw.line(
            ui.surface,
            (77, 91, 107),
            (tile.x + 4, tile.y + 3),
            (tile.right - 4, tile.y + 3),
            2,
        )

    if food is not None:
        position = center(food)
        pygame.draw.circle(ui.surface, (66, 34, 43), position, cell // 2 - 1)
        pygame.draw.circle(ui.surface, s.FOOD_COLOR, position, max(4, cell // 3))
        pygame.draw.circle(
            ui.surface,
            (255, 202, 195),
            (position[0] - 2, position[1] - 2),
            max(2, cell // 10),
        )

    for index, (x, y) in reversed(list(enumerate(body))):
        tile = pygame.Rect(
            rect.x + x * cell + 2, rect.y + y * cell + 2, cell - 4, cell - 4
        )
        pygame.draw.rect(
            ui.surface,
            s.GREEN if index == 0 else s.SNAKE_GREEN,
            tile,
            border_radius=max(3, cell // 4),
        )
        if index == 0:
            dx, dy = direction.value
            cx, cy = tile.center
            for side in (-1, 1):
                eye = (
                    cx + dx * cell // 5 - dy * side * cell // 5,
                    cy + dy * cell // 5 + dx * side * cell // 5,
                )
                pygame.draw.circle(ui.surface, s.BACKGROUND, eye, max(2, cell // 12))
