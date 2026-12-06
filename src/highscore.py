import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

from .settings import DIFFICULTIES, SCORE_PATH


@contextmanager
def _score_lock(path: Path):
    """Use a separate file so replacing the JSON does not replace the lock."""
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


class HighScoreManager:
    def __init__(self, path: Path = SCORE_PATH):
        self.path = Path(path)
        self.scores = dict.fromkeys(DIFFICULTIES, 0)
        self.last_error: str | None = None
        self._load()

    def _load(self) -> None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Score data must be an object")
            for name in self.scores:
                value = data.get(name, 0)
                # bool is an int subclass; true is not a valid high score.
                if type(value) is int and value >= 0:
                    self.scores[name] = value
                else:
                    self.last_error = "Invalid score values were ignored."
        except FileNotFoundError:
            self._save()
        except (OSError, ValueError, UnicodeError) as error:
            self.last_error = f"Could not load scores: {error}"

    def get(self, difficulty: str) -> int:
        return self.scores[difficulty]

    def update(self, difficulty: str, score: int, ai_mode: bool = False) -> bool:
        if ai_mode or type(score) is not int or score <= self.scores[difficulty]:
            return False
        self.scores[difficulty] = score
        self._save()
        return True

    def _save(self) -> None:
        temporary: Path | None = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with _score_lock(self.path.with_name(self.path.name + ".lock")):
                # Preserve records saved by another game window since loading.
                try:
                    latest = json.loads(self.path.read_text(encoding="utf-8"))
                    if isinstance(latest, dict):
                        for name in self.scores:
                            value = latest.get(name, 0)
                            if type(value) is int and value >= 0:
                                self.scores[name] = max(self.scores[name], value)
                except (FileNotFoundError, ValueError, UnicodeError):
                    pass
                # Finish the temporary file before replacing the previous record.
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    suffix=".tmp",
                    dir=self.path.parent,
                    delete=False,
                ) as handle:
                    temporary = Path(handle.name)
                    json.dump(self.scores, handle, indent=2)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, self.path)
            self.last_error = None
        except OSError as error:
            self.last_error = f"Could not save scores: {error}"
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
