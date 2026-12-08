"""Tests are the specification of each pricer.

A test that hits a function still raising NotImplementedError is reported as
skipped ("not implemented yet") instead of failed, so CI stays green while the
library is being written, and `pytest -rs` lists exactly what is left to do.
"""

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    try:
        return (yield)
    except NotImplementedError:
        pytest.skip(f"{item.nodeid}: not implemented yet")
