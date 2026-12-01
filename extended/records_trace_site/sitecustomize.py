"""Q-236's records trace in a test's Python child (`extended/records_trace.py`): on PYTHONPATH only while a trace runs.

Loads `extended/records_trace.py` by its path (the child's own `sys.path` is left as it was) and starts the trace when
`S2X_RECORDS_TRACE` names a folder; otherwise it does nothing. Any error is swallowed: an observer never breaks the
child it observes."""
import os

if os.environ.get("S2X_RECORDS_TRACE"):
    try:
        import importlib.util as _u

        _p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "records_trace.py")
        _s = _u.spec_from_file_location("_s2x_records_trace", _p)
        _m = _u.module_from_spec(_s)
        _s.loader.exec_module(_m)
        _m.start()
    except Exception:
        pass
