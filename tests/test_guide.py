"""The guide for agents writing bots, ``src/tgforge/AGENTS.md`` (DEC-117, DEC-133).

Every ``python`` block of the guide is executed in order in one namespace, like the README's (DEC-066), with
``__name__`` not ``"__main__"`` so no bot polls; the ``test_*`` functions of its "Testing" section are then called
against ``MockBot`` / ``AsyncMockBot``, and the handlers of the other sections are driven here with ``feed_*``. The
blocks follow the DEC-081 names (DEC-121); the guide has every generated block filled by ``python -m codegen``
(``tests/test_regenerate.py`` checks they are current and that every option and filter is mentioned); ``python -m
tgforge agents`` prints the packaged file and the built wheel contains it.
"""

from __future__ import annotations

import ast
import asyncio
import inspect
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest
from codegen.docs import BLOCKS, OPEN

import tgforge.__main__ as cli
from tgforge._health_server import HealthServer
from tgforge.errors import MessageNotModified
from tgforge.health import HealthStatus
from tgforge.testing import MockBot

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "src" / "tgforge" / "AGENTS.md"
USER_ID = 1001


def text() -> str:
    return GUIDE.read_text(encoding="utf-8")


def blocks() -> list[str]:
    return re.findall(r"^```python\n(.*?)^```$", text(), re.M | re.S)


def run_guide() -> dict[str, Any]:
    namespace: dict[str, Any] = {"__name__": "guide"}
    for index, block in enumerate(blocks()):
        exec(compile(block, f"AGENTS.md block {index + 1}", "exec"), namespace)  # noqa: S102 (our own guide)
    return namespace


# --- The code runs ----------------------------------------------------------------------------------------------------


def test_guide_tests_pass() -> None:
    namespace = run_guide()
    tests = {name: value for name, value in namespace.items() if name.startswith("test_") and callable(value)}
    assert sorted(tests) == [
        "test_blocked_user_is_dropped",
        "test_downloaded_file",
        "test_errors_reach_on_error",
        "test_question_dialog",
        "test_report_in_background",
    ]
    for test in tests.values():
        result = test()
        if inspect.iscoroutine(result):
            asyncio.run(result)


def test_complete_bot_buttons() -> None:
    namespace = run_guide()
    bot = MockBot()
    namespace["register"](bot)
    bot.feed_callback_query("hours", user_id=USER_ID)
    bot.feed_message("/cancel", user_id=USER_ID)  # no state: state="*" does not match, nothing is sent
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_callback_query("ask", user_id=USER_ID)
    bot.feed_message("/cancel", user_id=USER_ID)
    assert [(call.method, call.params.get("text")) for call in bot.calls] == [
        ("answer_callback_query", "Mon-Fri, 9:00-18:00"),  # answered by the handler, no auto-answer after it
        ("send_message", "Hi! How can I help?"),
        ("edit_message_text", "Send your question in one message."),
        ("answer_callback_query", None),
        ("send_message", "Cancelled."),
    ]
    assert bot.calls[0].params["show_alert"] is True
    keyboard = bot.calls[1].params["reply_markup"]
    assert [[button.callback_data for button in row] for row in keyboard.inline_keyboard] == [["ask"], ["hours"]]
    assert bot.state(user_id=USER_ID).get() is None


def test_keyboards_and_html() -> None:
    namespace = run_guide()
    bot = MockBot()
    namespace["register_orders"](bot)
    bot.feed_message("/orders", user_id=USER_ID, first_name="<Taras>")
    sent = bot.calls[-1].params
    assert sent["text"] == "Hi, <b>&lt;Taras&gt;</b>! Your orders:"
    assert sent["parse_mode"] == "HTML"
    rows = sent["reply_markup"].inline_keyboard
    assert [row[0].callback_data for row in rows[:-1]] == ["order:1", "order:2", "order:3", "order:4"]
    assert [button.text for button in rows[-1]] == ["1/3", "›", "»"]
    bot.set_error("edit_message_text", MessageNotModified)  # the same page again
    bot.feed_callback_query("orders:3", user_id=USER_ID)
    assert [call.method for call in bot.calls[1:]] == ["edit_message_text", "answer_callback_query"]
    assert bot.calls[1].params["text"] == "Page 3"


def test_long_texts_mass_sends_albums_throttling() -> None:
    namespace = run_guide()
    bot = MockBot()
    namespace["register_more"](bot)
    bot.feed_message("/terms", user_id=USER_ID)
    parts = [call.params for call in bot.calls]
    assert len(parts) > 1 and all(len(part["text"]) <= 4096 for part in parts)
    assert "reply_parameters" in parts[0] and "reply_parameters" not in parts[1]
    bot.calls.clear()
    for message_id in (301, 302):
        photo = {"file_id": f"p{message_id}", "file_unique_id": f"u{message_id}", "width": 1, "height": 1}
        chat = {"id": USER_ID, "type": "private"}
        part = {"message_id": message_id, "date": 1, "chat": chat, "media_group_id": "a1", "photo": [photo]}
        bot.feed_update({"update_id": message_id, "message": part})
    bot.flush_albums()
    assert [call.params["text"] for call in bot.calls] == ["Got 2 photos"]
    bot.calls.clear()
    bot.feed_message("/announce Shop closed on Monday", user_id=USER_ID)
    bot.feed_message("/announce again", user_id=USER_ID)  # inside the 60 s window: on_throttled
    bot.feed_message("/announce", user_id=2002)  # not staff: no handler
    bot.close_client()  # waits for the broadcast in the background
    sent = [(call.params["chat_id"], call.params["text"]) for call in bot.calls]
    assert (USER_ID, "One announcement a minute, please.") in sent
    assert [chat_id for chat_id, text in sent if text == "Shop closed on Monday"] == [1001, 1002, 1003]
    assert len(sent) == 4


def test_errors_section() -> None:
    namespace = run_guide()
    bot = MockBot()
    assert namespace["notify"](bot, USER_ID, "Your order shipped") is True
    assert bot.calls[-1].params == {"text": "Your order shipped", "chat_id": USER_ID}


def test_entry_points_do_not_run_on_import() -> None:
    code = "\n".join(blocks())
    assert code.count('if __name__ == "__main__":') == 2
    assert 'bot = Bot(os.environ["BOT_TOKEN"])' in code
    assert 'AsyncBot(os.environ["BOT_TOKEN"])' in code


# --- The text ---------------------------------------------------------------------------------------------------------


def test_guide_names_parameters_in_full() -> None:
    # DEC-081, DEC-121: bare names and parameters only; attributes and keywords are Bot API names
    short = {"ctx", "msg", "cb", "query"}
    used = {
        node.id if isinstance(node, ast.Name) else node.arg
        for block in blocks()
        for node in ast.walk(ast.parse(block))
        if (isinstance(node, ast.Name) and node.id in short) or (isinstance(node, ast.arg) and node.arg in short)
    }
    assert used == set()


def test_guide_has_every_generated_list() -> None:
    assert {match[1] for match in OPEN.finditer(text())} == set(BLOCKS)


def test_guide_covers_the_item() -> None:
    guide = text()
    for words in (
        "python -m tgforge agents -o AGENTS.md",
        "python -m tgforge doc <name>",
        "llms-full.txt",
        "examples/",
        "`message.reply(...)`",
        "`F`",
        "`ctx`",
        "run_in_background",
        "never block the event loop",
        "No token in code, logs",
        "MockBot",
        "bot.set_file(file_id, data)",
    ):
        assert words in guide, words


HEALTHCHECK = re.compile(r'^      test: \["CMD", "python", "-c", "(.*)"\]$', re.M)


def healthcheck(document: str) -> str:
    """The Python probe of the Docker ``healthcheck`` of a document (exactly one)."""
    [probe] = HEALTHCHECK.findall(document)
    return probe


def test_health_check_section() -> None:
    guide = text()
    for words in ("bot.health()", "run_polling(health_port=8080)", "127.0.0.1", 'health_host="0.0.0.0"', "`ports:`"):
        assert words in guide, words
    assert "127.0.0.1:8080/health" in healthcheck(guide)


@pytest.mark.parametrize(("healthy", "exit_code"), [(True, 0), (False, 1)])
def test_healthcheck_probe_fails_when_stale(healthy: bool, exit_code: int) -> None:
    """The guide's probe, run as Docker runs it, exits 0 on the 200 and non-zero on the 503 (a real loopback server,
    as the endpoint's own tests; the probe runs in a child process, outside the ``no_network`` guard)."""
    status = HealthStatus(running=True, last_poll_at=None, age=1.0 if healthy else 500.0, healthy=healthy)
    server = HealthServer("127.0.0.1", 0, lambda: status)
    server.start()
    try:
        probe = healthcheck(text()).replace("127.0.0.1:8080", f"127.0.0.1:{server.address[1]}")
        result = subprocess.run([sys.executable, "-c", probe], capture_output=True, timeout=60, check=False)  # noqa: S603
    finally:
        server.close()
    assert result.returncode == exit_code, result.stderr


def test_root_agents_md_points_to_the_guide() -> None:
    assert "src/tgforge/AGENTS.md" in (ROOT / "AGENTS.md").read_text(encoding="utf-8")


# --- The command and the wheel ----------------------------------------------------------------------------------------


def test_agents_command_prints_the_packaged_guide(capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    assert cli.main(["agents"]) == 0
    assert capsysbinary.readouterr().out == GUIDE.read_bytes()


def test_agents_output_writes_the_bytes(tmp_path: Path, capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    target = tmp_path / "AGENTS.md"
    target.write_text("an older guide\n", encoding="utf-8")
    assert cli.main(["agents", "--output", str(target)]) == 0
    assert target.read_bytes() == GUIDE.read_bytes()  # replaced, no BOM, LF line ends
    assert cli.main(["agents", "-o", str(tmp_path / "copy.md")]) == 0
    assert (tmp_path / "copy.md").read_bytes() == GUIDE.read_bytes()
    assert capsysbinary.readouterr().out == b""


def test_agents_output_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["agents", "-o", str(tmp_path / "missing" / "AGENTS.md")]) == 1
    assert "cannot write" in capsys.readouterr().err


def test_python_m_tgforge_agents() -> None:
    path = os.pathsep.join([str(ROOT / "src"), os.environ.get("PYTHONPATH", "")])
    result = subprocess.run(  # noqa: S603 - fixed arguments
        [sys.executable, "-m", "tgforge", "agents"],
        capture_output=True,
        env={**os.environ, "PYTHONPATH": path},
        cwd=ROOT,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == GUIDE.read_bytes()  # UTF-8 whatever the console's code page


def test_wheel_contains_the_guide(tmp_path: Path) -> None:
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")
    result = subprocess.run(  # noqa: S603 - fixed arguments, the repository's own build
        [uv, "build", "--wheel", "--offline", "--no-progress", "--out-dir", str(tmp_path), str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        assert archive.read("tgforge/AGENTS.md") == GUIDE.read_bytes()
        assert not [name for name in archive.namelist() if "llms" in name]  # DEC-118: not in the wheel
