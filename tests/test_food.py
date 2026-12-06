import random

from src.food import Food


def test_food_uses_only_free_cell():
    food = Food()
    assert food.spawn(2, 2, {(0, 0), (0, 1), (1, 0)}, random.Random(1)) == (1, 1)
    assert food.position == (1, 1)


def test_full_board_has_no_food():
    food = Food((0, 0))
    assert food.spawn(1, 1, {(0, 0)}, random.Random(1)) is None
    assert food.position is None


def test_food_stays_in_bounds_and_avoids_obstacles_and_body():
    food = Food()
    occupied = {(1, 1), (2, 2), (0, 0)}
    rng = random.Random(32)
    for _ in range(100):
        x, y = food.spawn(4, 3, occupied, rng)
        assert 0 <= x < 4 and 0 <= y < 3
        assert (x, y) not in occupied
