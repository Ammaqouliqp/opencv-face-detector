"""Compatibility entry point. Prefer python main.py."""
from main import main, preview

if __name__ == "__main__":
    raise SystemExit(main())
