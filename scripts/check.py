#!/usr/bin/env python3
"""Run repository offline checks. No services, downloads or gateway calls."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ORDER = ROOT / "workshops" / "order_workshop"


def run(args, cwd=ORDER):
    print(f"\n[{cwd.relative_to(ROOT)}] {' '.join(map(str, args))}", flush=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.run(args, cwd=cwd, env=env, check=True)


def main():
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")
    for command in ("bash", "node"):
        if shutil.which(command) is None:
            raise SystemExit(f"Missing offline prerequisite: {command}")
    python = sys.executable
    # Use an explicit source allowlist so generated Bench/runtime files are never scanned.
    source_roots = (ORDER / "order_lab", ORDER / "tests", ORDER / "extra", ROOT / "scripts")
    sources = list(ORDER.glob("*.py"))
    for directory in source_roots:
        sources.extend(directory.rglob("*.py"))
    for path in sorted(sources):
        compile(path.read_bytes(), str(path), "exec")
    print(f"Python syntax OK: {len(sources)} source files.", flush=True)
    for name in ("lab", "env.sh", "download.sh", "extract.sh", "test_install.sh"):
        run(["bash", "-n", name])
    run([python, "doctor.py", "demo"])
    run([python, "demo.py"])
    run([python, "-m", "unittest", "discover", "-s", "tests", "-v"])
    run([python, "check_docs.py"])
    run(["node", "tests/forms.cjs"])
    run(["node", "extra/check_summary.cjs"])
    print("\nAll configured offline checks passed.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from error
