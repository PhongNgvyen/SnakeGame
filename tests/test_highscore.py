import json

import pytest

from src.highscore import HighScoreManager


def test_missing_file_is_created(tmp_path):
    path = tmp_path / "data" / "scores.json"
    manager = HighScoreManager(path)
    assert manager.get("Easy") == 0
    assert json.loads(path.read_text(encoding="utf-8"))["Easy"] == 0


def test_save_and_load_separate_difficulties(tmp_path):
    path = tmp_path / "scores.json"
    manager = HighScoreManager(path)
    assert manager.update("Easy", 20)
    assert manager.update("Hard", 50)
    loaded = HighScoreManager(path)
    assert loaded.get("Easy") == 20
    assert loaded.get("Medium") == 0
    assert loaded.get("Hard") == 50


def test_lower_scores_and_ai_do_not_overwrite_record(tmp_path):
    manager = HighScoreManager(tmp_path / "scores.json")
    manager.update("Medium", 30)
    assert not manager.update("Medium", 10)
    assert not manager.update("Medium", 500, ai_mode=True)
    assert manager.get("Medium") == 30


@pytest.mark.parametrize(
    "contents",
    [
        "not JSON",
        "[]",
        "null",
        '{"Easy": true}',
        '{"Easy": -2}',
        '{"Easy": "99"}',
        '{"Hard": 2.5}',
    ],
)
def test_invalid_file_recovers_without_crashing(tmp_path, contents):
    path = tmp_path / "scores.json"
    path.write_text(contents, encoding="utf-8")
    manager = HighScoreManager(path)
    assert manager.get("Easy") == 0
    assert manager.get("Hard") == 0
    manager.update("Hard", 10)
    assert HighScoreManager(path).get("Hard") == 10


def test_invalid_utf8_recovers(tmp_path):
    path = tmp_path / "scores.json"
    path.write_bytes(b"\xff\xfe")
    assert HighScoreManager(path).get("Easy") == 0


def test_write_failure_keeps_in_memory_record_and_reports_error(tmp_path):
    manager = HighScoreManager(tmp_path / "scores.json")
    manager.path = tmp_path  # A directory cannot be replaced with a score file.
    manager.update("Easy", 40)
    assert manager.get("Easy") == 40
    assert manager.last_error is not None


def test_two_open_games_preserve_each_others_records(tmp_path):
    path = tmp_path / "scores.json"
    first = HighScoreManager(path)
    second = HighScoreManager(path)
    first.update("Easy", 100)
    second.update("Hard", 10)
    second.update("Easy", 20)
    loaded = HighScoreManager(path)
    assert loaded.get("Easy") == 100
    assert loaded.get("Hard") == 10


def _concurrent_updates(path, difficulty, barrier):
    manager = HighScoreManager(path)
    barrier.wait(timeout=15)
    for score in range(10, 110, 10):
        manager.update(difficulty, score)


def test_simultaneous_processes_preserve_records(tmp_path):
    import multiprocessing

    path = tmp_path / "scores.json"
    HighScoreManager(path)
    context = multiprocessing.get_context("spawn")
    barrier = context.Barrier(3)
    workers = [
        context.Process(target=_concurrent_updates, args=(path, name, barrier))
        for name in ("Easy", "Hard")
    ]
    try:
        for worker in workers:
            worker.start()
        barrier.wait(timeout=15)
        for worker in workers:
            worker.join(timeout=15)
            assert worker.exitcode == 0
        loaded = HighScoreManager(path)
        assert loaded.get("Easy") == 100
        assert loaded.get("Hard") == 100
    finally:
        for worker in workers:
            if worker.is_alive():
                worker.terminate()
                worker.join(timeout=5)
