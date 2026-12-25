"""Helpers of luck.py: how a signed-in program is asked, how replies are kept, and the list of models at OpenRouter.

This is not the file that was frozen. The whole one (SHA-256 1e2fa2eabcc103d53d5ba6891719df037c31468a7443eabd62ad9182ff9d28a3) holds nine earlier tests with
their questions; they are not part of this study and may be needed again, so they are not published. Here is what luck.py and its tests use, word for word: Failed, start, numbers, claude, codex, kiro, Over, in_folder, tool, Notebook, say, HERE, STORE, SYSTEM, AT_ONCE, CHEAP, WIDE.
"""

from __future__ import annotations
import json
import os
import subprocess
import tempfile
import threading
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


STORE = Path(os.environ.get("ODDITIES", HERE / "oddities"))


SYSTEM = "You are a helpful assistant."


AT_ONCE, PATIENCE, LEAST, SECOND, THIRD = int(os.environ.get("AT_ONCE", "6")), int(os.environ.get("PATIENCE", "900")), 0.10, 100, 200


class Failed(Exception):
    """The tool gave no reply. The text says why."""


def start(command: list[str], text: str, folder: Path, **more: str) -> list[dict[str, object]]:
    """What the tool writes, one record for each line."""
    done = subprocess.run(command, input=text, cwd=folder, env=os.environ | more, capture_output=True, text=True, timeout=PATIENCE, check=False)  # noqa: S603
    records = []
    for line in done.stdout.splitlines():
        try:
            records.append(json.loads(line))
        except ValueError:
            continue
    if not records:
        raise Failed((done.stderr or done.stdout)[-400:])
    return [record for record in records if isinstance(record, dict)]


def numbers(usage: dict[str, object]) -> dict[str, int]:
    """The plain counts of tokens, for the register of costs."""
    return {name: value for name, value in usage.items() if isinstance(value, int) and value}


def claude(model: str, text: str, folder: Path, tools: bool) -> dict[str, object]:
    """``claude-haiku-4-5@off`` is asked without thinking, ``claude-haiku-5-5@low`` with the least effort; the newest models always think."""
    model, _, way = model.partition("@")
    command = ["claude", "-p", "--model", model, "--effort", way if way not in ("", "off") else "medium", "--system-prompt", SYSTEM, "--tools", "Read,Grep,Glob" if tools else "", "--restricted", "--setting-sources", ""]
    command += ["--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
    off = {f"CLAUDE_CODE_DISABLE_{name}": "1" for name in ("CLAUDE_MDS", "AUTO_MEMORY", "GIT_INSTRUCTIONS", "ATTACHMENTS", "BUNDLED_SKILLS")}
    off |= {"MAX_THINKING_TOKENS": "0"} if way == "off" else {}
    records = start(command, text, folder, **off)
    end = next((record for record in records if record.get("type") == "result"), None)
    if end is None or end.get("is_error") or not isinstance(end.get("result"), str):
        raise Failed(str((end or {}).get("result") or records[-1])[:400])
    used = [part["name"] for record in records if record.get("type") == "assistant" for part in record["message"]["content"] if part.get("type") == "tool_use"]
    limits = [record["rate_limit_info"].get("unifiedWindows", {}) for record in records if record.get("type") == "rate_limit_event"]
    spent = {name: window.get("utilization") for name, window in (limits[-1] if limits else {}).items()}
    return {"reply": end["result"], "used": used, "version": ",".join(end.get("modelUsage", {})), "worth": end.get("total_cost_usd"), "tokens": end["usage"].get("output_tokens"), "usage": numbers(end["usage"]), "limits": spent}


def codex(model: str, text: str, folder: Path, tools: bool) -> dict[str, object]:
    model, _, way = model.partition("@")
    note = STORE / "system.md"
    note.write_text(SYSTEM + "\n", encoding="utf-8")
    command = ["codex", "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-rules", "-s", "read-only", "--web-search", "disabled", "--no-subagents", "--no-read-memories"]
    command += ["-m", model, "--effort", way or "medium", "-c", f"model_instructions_file={json.dumps(str(note))}"]
    for name in ("include_permissions_instructions", "include_apps_instructions", "include_collaboration_mode_instructions", "include_environment_context", "skills.include_instructions"):
        command += ["-c", f"{name}=false"]
    for name in ("apps", "plugins", "multi_agent", *(() if tools else ("shell_tool", "unified_exec"))):
        command += ["--disable", name]
    records = start([*command, "-"], text, folder, CODEX_HOME=os.environ.get("CLEAN_CODEX", str(Path.home() / ".codex-clean")))
    parts = [record["item"] for record in records if record.get("type") == "item.completed"]
    said = [part["text"] for part in parts if part.get("type") == "agent_message"]
    end = next((record for record in records if record.get("type") == "turn.completed"), None)
    if end is None or not said:
        raise Failed(str(next((record for record in records if "fail" in str(record.get("type")) or record.get("type") == "error"), records[-1]))[:400])
    return {"reply": said[-1], "used": [part["type"] for part in parts if part.get("type") not in ("agent_message", "reasoning")], "version": model, "tokens": end["usage"].get("output_tokens"), "usage": numbers(end["usage"])}


def kiro(model: str, text: str, folder: Path, tools: bool) -> dict[str, object]:
    may = ["fs_read"] if tools else []
    agent = {"name": "plain", "description": "plain", "prompt": SYSTEM, "tools": may, "allowedTools": may, "resources": [], "hooks": {}, "mcpServers": {}, "includeMcpJson": False}
    (folder / ".kiro/agents").mkdir(parents=True)
    (folder / ".kiro/agents/plain.json").write_text(json.dumps(agent), encoding="utf-8")
    command = ["kiro-cli", "chat", "--no-interactive", "--agent", "plain", "--model", model.removeprefix("kiro/"), "--trust-tools=" + ",".join(may), "--output-format", "stream-json"]
    records = [(record.get("type"), record.get("data") or {}) for record in start(command, text, folder)]
    end = next((data for kind, data in records if kind == "runFinished"), None)
    if end is None or end.get("status") != "success":
        raise Failed(str(end or records[-1])[:400])
    steps = [data.get("update") or {} for kind, data in records if kind == "sessionUpdate"]
    said = "".join(step["content"].get("text", "") for step in steps if step.get("sessionUpdate") == "agent_message_chunk") if end.get("finalTextTruncated") else end.get("finalText")
    if not said:
        raise Failed("no text")
    credits_ = sum(use["value"] for kind, data in records if kind == "metadata" for use in data.get("meteringUsage", []))
    return {"reply": said, "used": [str(step.get("title") or step.get("kind")) for step in steps if step.get("sessionUpdate") == "tool_call"], "version": model, "credits": credits_}


CHEAP = ("deepseek/deepseek-v4.1-flash-1214", "qwen/qwen4-35b-a3b", "mistralai/mistral-5-flash", "xiaomi/mimo-v2.6-flash")


WIDE = (  # three of them are also asked through Kiro, so that the way of asking can be told from the model
    "deepseek/deepseek-v3.2", "qwen/qwen3-coder-next", "z-ai/glm-5", "z-ai/glm-5.3", "z-ai/glm-5.3-flash", "google/gemma-4-31b-it", "google/gemma-4-26b-a4b-it", "google/gemini-4-hydrogen",
    "nvidia/nemotron-3.5-lightning", "nvidia/nemotron-3-ultra-550b-a55b", "particle-ai/particle-1", "prime-intellect/intellect-4", "minimax/minimax-m4", "minimax/minimax-m2.5",
    "moonshotai/kimi-k3.1-pro", "x-ai/grok-4.7",
)  # fmt: skip


class Over(Exception):
    """No more requests of this kind today."""


def in_folder(item: dict[str, object], do):
    """Does something in a folder of its own that holds the file of the item, if it has one."""
    with tempfile.TemporaryDirectory(prefix="odd-") as folder:
        if "file" in item:
            (Path(folder) / str(item["file"])).write_text(str(item["content"]), encoding="utf-8")
        return do(Path(folder))


def tool(model: str):
    return kiro if model.startswith("kiro/") else claude if model.startswith("claude-") else codex


class Notebook:
    """Every reply on a line of its own; what is there is not asked for again."""

    def __init__(self) -> None:
        STORE.mkdir(parents=True, exist_ok=True)
        self.path, self.lock = STORE / "replies.jsonl", threading.Lock()
        lines = self.path.read_text(encoding="utf-8").splitlines() if self.path.exists() else []
        self.rows = {(row["model"], row["place"]): row for row in map(json.loads, lines)}

    def keep(self, row: dict[str, object]) -> None:
        with self.lock, self.path.open("a", encoding="utf-8") as out:
            self.rows[row["model"], row["place"]] = row
            out.write(json.dumps(row, ensure_ascii=False) + "\n")

    def replies(self, model: str) -> dict[str, dict[str, object]]:
        return {place: row for (name, place), row in self.rows.items() if name == model and row.get("reply") is not None}


def say(text: str) -> None:
    print(f"{datetime.now():%H:%M:%S}  {text}", flush=True)  # noqa: DTZ005 - the clock on the wall
