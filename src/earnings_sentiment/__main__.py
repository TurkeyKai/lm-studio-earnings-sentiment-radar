"""Allow running as `python3 -m earnings_sentiment`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
