from .settings import Direction, Point


class Snake:
    def __init__(self, body: list[Point], direction: Direction = Direction.RIGHT):
        if not body:
            raise ValueError("A snake needs at least one cell")
        self.body = list(body)
        self.direction = direction
        self._turned = False

    @property
    def head(self) -> Point:
        return self.body[0]

    @property
    def next_head(self) -> Point:
        dx, dy = self.direction.value
        return self.head[0] + dx, self.head[1] + dy

    def request_direction(self, direction: Direction) -> bool:
        # Multiple key events before a move must not allow reversing into the neck.
        if self._turned or direction in (self.direction, self.direction.opposite):
            return False
        self.direction = direction
        self._turned = True
        return True

    def move(self, grow: bool = False) -> None:
        self.body.insert(0, self.next_head)
        if not grow:
            self.body.pop()
        self._turned = False
