#!/usr/bin/env python3
"""核对隐私保护指引（AC1/AC2/AC3）。exit 0 为通过，exit 1 为不通过。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from privacy_guide.checker import main

if __name__ == "__main__":
    raise SystemExit(main())
