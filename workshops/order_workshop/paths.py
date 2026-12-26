"""Keep workshop writes inside the current project, including test fixtures."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def local(path):
    path = Path(path).absolute()
    if not path.is_relative_to(ROOT) or path.resolve() != path:
        raise SystemExit(f"Expected a project path without symlinks: {path}")
    return path
