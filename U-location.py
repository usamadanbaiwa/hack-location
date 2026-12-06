"""Compatibility launcher. Prefer main.py or the hack-location command."""
from hack_location.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
