import os
import sys

PACKAGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("src", "scripts"):
    path = os.path.join(PACKAGE, sub)
    if path not in sys.path:
        sys.path.insert(0, path)
