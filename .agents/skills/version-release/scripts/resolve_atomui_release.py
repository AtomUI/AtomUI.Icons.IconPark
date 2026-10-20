#!/usr/bin/env python3
"""Compatibility entry point; the implementation lives in scripts/release."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts/release"))
from release_core import ReleaseResolution, ReleaseResolutionError, resolve_release, main
if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
