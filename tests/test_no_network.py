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
    path = [str(SRC), str(SRC.parent), os.environ.get("PYTHONPATH")]  # tgforge and codegen
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(filter(None, path)))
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

        def test_swallowed_urlopen():
            from codegen.fetch_docs import fetch

            try:
                fetch()
            except Exception:
                pass

        def test_offline():
            assert True
        """
    )
    result = pytester.runpytest_subprocess("-p", "no:cacheprovider")
    result.assert_outcomes(passed=3, errors=2)
    result.stdout.fnmatch_lines(["*the test tried to reach the network: POST getMe*"])
    result.stdout.fnmatch_lines(["*the test tried to reach the network: urlopen core.telegram.org*"])
    result.stdout.no_fnmatch_line("*AAH-secret-token*")
