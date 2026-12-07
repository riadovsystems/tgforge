import re
from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "bot_api.html"


def _heading(anchor: str) -> str:
    html = FIXTURE.read_text(encoding="utf-8")
    pattern = rf'<h(\d)><a class="anchor" name="{anchor}"[^>]*>.*?</a>([^<]+)</h\1>'
    match = re.search(pattern, html, re.DOTALL)
    assert match, f"section {anchor!r} not found in the recorded docs"
    return match.group(2).strip()


def test_recent_changes_section() -> None:
    assert _heading("recent-changes") == "Recent changes"


def test_available_methods_section() -> None:
    assert _heading("available-methods") == "Available methods"
