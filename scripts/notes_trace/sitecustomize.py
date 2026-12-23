"""Loaded by every traced Python child (PYTHONPATH, scripts/notes_trace/plugin.py): the same record-touch hook."""
import os
import sys

if os.environ.get("S2X_NOTES_TRACE"):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import touch
        touch.install(child=True)
    finally:
        sys.path.pop(0)
