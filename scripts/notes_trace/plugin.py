"""pytest plugin of the notes tier's measurement (`-p plugin`, this folder on PYTHONPATH): names the running test to
touch.py's hook, clears every functools cache before each test (so a cached read is seen in each test that uses it), and
writes each test's seconds. A read made while a module is collected, or in a fixture wider than one test, is named as
the module's: every test of the module is then a touching test (scripts/notes_tier.py)."""
from __future__ import annotations

import functools
import gc
import os

import pytest

import touch

W = functools._lru_cache_wrapper


def pytest_configure(config):
    here = os.path.dirname(os.path.abspath(__file__))
    pp = os.environ.get("PYTHONPATH", "")
    if here not in pp.split(os.pathsep):
        os.environ["PYTHONPATH"] = here + (os.pathsep + pp if pp else "")
    touch.install()


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    os.environ["S2X_NOTES_TEST"] = "MODULE " + collector.nodeid.split("::")[0]
    yield
    os.environ["S2X_NOTES_TEST"] = "(outside a test)"


@pytest.hookimpl(hookwrapper=True)
def pytest_fixture_setup(fixturedef, request):
    old = os.environ.get("S2X_NOTES_TEST", "")
    if fixturedef.scope != "function":
        os.environ["S2X_NOTES_TEST"] = "MODULE " + request.node.nodeid.split("::")[0]
    yield
    os.environ["S2X_NOTES_TEST"] = old


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    for o in gc.get_objects():
        if type(o) is W:
            try:
                o.cache_clear()
            except Exception:
                pass
    os.environ["S2X_NOTES_TEST"] = item.nodeid
    yield
    os.environ["S2X_NOTES_TEST"] = "(outside a test)"


def pytest_runtest_logreport(report):
    if os.environ.get("PYTEST_XDIST_WORKER") or not hasattr(report, "node"):
        touch.note("time", f"{report.when} {report.duration:.4f} {report.outcome} {report.nodeid}")
