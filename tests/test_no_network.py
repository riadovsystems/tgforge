"""The ``no_network`` fixture of ``conftest.py``: a network attempt fails the test even when library code swallows the
error. Runs the real conftest in an inner pytest session (``pytester``, in a subprocess)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

CONFTEST = (Path(__file__).parent / "conftest.py").read_text(encoding="utf-8")
SRC = Path(__file__).parent.parent / "src"


def test_a_swallowed_network_attempt_fails_the_test(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    # the inner session runs elsewhere: a relative PYTHONPATH=src (the oldest-Python run) must still find tgforge
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")])))
    pytester.makeconftest(CONFTEST)
    pytester.makepyfile(
        test_inner="""
        from conftest import TOKEN
        from tgforge.bot import Bot

        def test_swallowed():
            with Bot(TOKEN, connect_retries=0, flood_retries=0) as bot:
                try:
                    bot.get_me()
                except Exception:
                    pass  # what library code catching Exception does

        def test_offline():
            assert True
        """
    )
    result = pytester.runpytest_subprocess("-p", "no:cacheprovider")
    result.assert_outcomes(passed=2, errors=1)
    result.stdout.fnmatch_lines(["*the test tried to reach the network: POST getMe*"])
    result.stdout.no_fnmatch_line("*AAH-secret-token*")
