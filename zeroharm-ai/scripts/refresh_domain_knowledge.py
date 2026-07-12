from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    command = [
        sys.executable,
        str(PROJECT_ROOT / "scripts" / "ingest_domain_knowledge.py"),
        "--all",
        "--parse-disasters",
        "--build-index",
    ]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()

