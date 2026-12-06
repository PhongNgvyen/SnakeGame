import argparse
import os


def main() -> None:
    parser = argparse.ArgumentParser(description="Snake / Pathfinder")
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Render ten frames without opening a desktop window",
    )
    args = parser.parse_args()
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    if args.smoke_test:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    # Import after selecting a video driver, so headless verification is reliable.
    from src.game import Game

    Game().run(max_frames=10 if args.smoke_test else None)


if __name__ == "__main__":
    main()
