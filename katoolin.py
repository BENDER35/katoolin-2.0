#!/usr/bin/env python3
"""Katoolin entry point.

All logic lives in :mod:`core.cli`; this file is intentionally tiny so the
interactive and non-interactive interfaces share the same code path.
"""

import sys

from core.cli import main

if __name__ == "__main__":
    sys.exit(main())
