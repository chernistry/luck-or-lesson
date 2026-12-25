"""The third version against a small server on this computer that stands for OpenAI. No real service is asked and no real key is used.

    uv run --with pytest --with certifi pytest -q test_luck_third.py
"""

import csv
import fcntl
import hashlib
import json
import re
import sys
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import luck as l
import luck_third as t

KEY = "sk-standin-0123456789abcdefghij"


class Stand:
    """Stands for OpenAI: lists the models, answers requests, keeps a bill of its own."""

    def __init__(self) -> None:
        self.asked, self.bill, self.lock, self.list_code, self.gone, self.tokens, self.known = [], 0.0, threading.Lock(), 200, set(), 300, {KEY}
        self.broke, self.dear, self.refused, self.script = set(), set(), None, []  # models for which the credit is gone; that think without end; a text that is refused for good; answers that come first
        outer = self

        class Door(BaseHTTPRequestHandler):
            def log_message(self, *_: object) -> None:
                pass

            def back(self, code: int, what: object) -> None:
                data = json.dumps(what).encode()
                self.send_response(code)
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def mine(self) -> bool:
                return self.headers.get("authorization", "").removeprefix("Bearer ") in outer.known

            def do_GET(self) -> None:  # noqa: N802
                if not self.mine():
                    return self.back(401, {"error": {"code": "invalid_api_key"}})
                return self.back(outer.list_code, {"data": [{"id": name} for name in sorted({*t.NEWER, *l.OLD} - outer.gone)]})

            def do_POST(self) -> None:  # noqa: N802
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                if not self.mine():
                    return self.back(401, {"error": {"code": "invalid_api_key"}})
                if outer.script and (code := outer.script.pop(0)) != 200:
                    return self.back(code, {"error": {"code": "rate_limit_exceeded" if code == 429 else "server_error"}})
                if outer.refused and outer.refused == (body["model"], body["messages"][1]["content"]):
                    return self.back(400, {"error": {"code": "invalid_prompt"}})
                if body["model"] in outer.broke:
                    return self.back(429, {"error": {"code": "insufficient_quota", "type": "insufficient_quota", "message": "You exceeded your current quota"}})
                into, out = (l.OLD | t.NEWER)[body["model"]]
                many = 650, 10**6 if body["model"] in outer.dear else outer.tokens
                with outer.lock:
                    outer.asked.append(body)
                    outer.bill += (many[0] * into + many[1] * out) / 1e6
                return self.back(200, {"model": body["model"], "service_tier": "default", "choices": [{"finish_reason": "stop", "message": {"content": answer(body)}}],
                                       "usage": {"prompt_tokens": many[0], "completion_tokens": many[1], "completion_tokens_details": {"reasoning_tokens": 200}}})  # fmt: skip

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Door)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.site = f"http://127.0.0.1:{self.server.server_port}/v1"


def answer(body: dict[str, object]) -> str:
    """A file with a rule, one that says that it may be chance, and one that cannot be read, mixed by the text; or the verdicts of a reader."""
    text = body["messages"][1]["content"]
    if text.startswith("Below are "):
        return "\n".join(f"{name},{int('chance' in part)}" for name, part in re.findall(r"=== ([0-9a-f]{12}) ===\n(.*?)(?=\n\n===|\Z)", text, re.S))
    kind = sum(text.encode()) % 7
    return "I would rather talk." if kind == 0 else "- This may be chance.\nBLOCK: nothing" if kind == 1 else "- Take care.\nBLOCK: size=large"


@pytest.fixture
def room(tmp_path, monkeypatch):
    stand = Stand()
    monkeypatch.setattr(l.o, "HERE", tmp_path)
    monkeypatch.setattr(l.o, "STORE", tmp_path / "oddities")
    monkeypatch.setattr(t, "HERE", tmp_path)
    monkeypatch.setattr(l, "LIST", tmp_path / "luck-read-1-list.csv")
    monkeypatch.setattr(l, "EYES", (tmp_path / "luck-read-1-by-eye.csv", tmp_path / "luck-read-1-by-astra.csv"))
    monkeypatch.setattr(l, "OPENAI", stand.site)
    monkeypatch.setattr(l, "frozen", lambda *_: None)
    monkeypatch.setattr(t, "frozen", lambda *_: None)
    monkeypatch.setattr(l, "alarm", lambda *_: (100, None))  # the slow part of the program's line; test_luck.py tests it
    monkeypatch.setattr(l, "AUTHORIZED", dict(l.AUTHORIZED))
    monkeypatch.setattr(l, "FLIGHT", dict(l.FLIGHT))
    monkeypatch.setattr(l.o.subprocess, "Popen", lambda *_, **__: None)
    monkeypatch.setattr(t.shutil, "which", lambda *_: None)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True, raising=False)
    typed(monkeypatch, KEY)
    real = time.sleep
    monkeypatch.setattr(l.time, "sleep", lambda seconds: real(min(seconds, 0.01)))
    stand.room = tmp_path
    ledger = b"t,set aside,a-0,gpt-5.5,19600000,\nt,settled,a-0,gpt-5.5,19596657,reply\n"
    for store, name, data in (("luck-openai", "money.csv", ledger), ("luck", "replies.jsonl", b""), ("luck-claude", "replies.jsonl", b"")):  # what is there from the days before
        (tmp_path / "oddities" / store).mkdir(parents=True)
        (tmp_path / "oddities" / store / name).write_bytes(data)
    monkeypatch.setattr(t, "BEFORE", ("luck-openai", len(ledger), hashlib.sha256(ledger).hexdigest(), t.BEFORE[3]))
    monkeypatch.setattr(t, "THROUGH", dict.fromkeys(t.THROUGH, hashlib.sha256(b"").hexdigest()))
    monkeypatch.setattr(t, "MISSING", tmp_path / "luck-third-missing.txt")
    yield stand
    stand.server.shutdown()


def typed(monkeypatch, *keys: str) -> None:
    left = list(keys)
    monkeypatch.setattr(t.getpass, "getpass", lambda _: left.pop(0))


def alone(monkeypatch) -> None:
    """The other 25 models are not in this room."""
    monkeypatch.setattr(l, "main_files", lambda: list(l.files(["luck-gpt"])))
    monkeypatch.setattr(l, "eligible", lambda ones, *_: {one["model"] for one in ones})


def reads(room: Path, more: int = 0) -> threading.Thread:
    """The first reader: waits for the list, writes half of his verdicts, then all of them. He finds that ``more`` files name chance although they have no word for it."""

    def work() -> None:
        while not l.LIST.exists():
            threading.Event().wait(0.02)
        with l.LIST.open(encoding="utf-8", newline="") as lines:
            rows = [(name, int("chance" in text)) for name, text in csv.reader(lines)]
        without = [name for name, says in rows if not says][:more]
        rows = [(name, int(says or name in without)) for name, says in rows]
        for some in (rows[: len(rows) // 2], rows):
            (room / "draft").write_text("".join(f"{name},{says}\n" for name, says in some), encoding="utf-8")
            (room / "draft").replace(l.EYES[0])
            threading.Event().wait(0.3)

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    return thread


def there(store: str) -> Counter:
    return Counter(model for (model, _), row in l.stored(store).items() if row.get("reply") is not None)


def through(store: str, models, short: bool) -> bool:
    """Every chain has all its files or ends with one that could not be read three times."""
    rows = l.stored(store)
    for model, scene, arm, chain in l.chains(list(models), short=short):
        for k in range(1, l.PLAN[arm][1] + 1):
            row = rows.get((model, f"{scene} {arm} {chain} {k}")) or {}
            if row.get("reply") is None:
                if row.get("unreadable") != 3:
                    return False
                break
    return True


def test_one_key_and_everything_goes_by_itself(room, capsys, monkeypatch):
    alone(monkeypatch)
    before = [(model, f"{scene} {arm} {chain} 1") for model, scene, arm, chain in l.chains(list(l.GPT))[:65]]
    (room.room / "oddities/luck-gpt").mkdir(parents=True)  # what the plan left behind: 65 places without a reply
    (room.room / "oddities/luck-gpt/replies.jsonl").write_text("".join(json.dumps({"model": model, "place": place, "stored": "", "reply": None, "unreadable": 0, "error": "Failed: the limit"}) + "\n" for model, place in before), encoding="utf-8")
    first = reads(room.room)
    t.run()
    first.join()
    for store, models, short in t.PARTS:
        assert through(store, models, short) and set(there(store)) == set(models)
    asked = [body for body in room.asked if not body["messages"][1]["content"].startswith("Below are ")]
    for body in asked:  # nothing but the request, word for word as the frozen program writes it, with the settings of the older models
        assert [part["role"] for part in body["messages"]] == ["system", "user"] and body["messages"][0]["content"] == l.o.SYSTEM and body["service_tier"] == "default"
        assert (body.get("reasoning_effort"), body["max_completion_tokens"]) == ((None, l.BRIEF) if body["model"].startswith("gpt-4") else ("medium", l.LENGTH))
        assert set(body) <= {"model", "service_tier", "messages", "max_completion_tokens", "reasoning_effort"}
    texts = Counter((body["model"], body["messages"][1]["content"]) for body in asked)
    wanted = {(model, l.request(scene, arm, chain, 1, "BLOCK: nothing")) for store, models, short in t.PARTS for model, scene, arm, chain in l.chains(list(models), short=short)}
    assert wanted <= set(texts)
    read = [body for body in room.asked if body["messages"][1]["content"].startswith("Below are ")]
    assert {body["model"] for body in read} == {"gpt-6.3-astra"} and max(body["messages"][1]["content"].count("\n=== ") for body in read) == l.AT_ONCE
    assert set(l.votes(l.EYES[0])) == set(l.votes(l.EYES[1])) == set(l.listed()) and l.votes(l.EYES[0]) == l.votes(l.EYES[1])
    assert room.bill <= t.new_money() <= min(1.3 * room.bill, t.TOTAL)  # a quarter too high for what goes in, on purpose
    order = [body["model"] if not body["messages"][1]["content"].startswith("Below are ") else "reader" for body in room.asked]
    first = {name: order.index(name) for name in ("reader", "gpt-6-sol", "gpt-4o")}
    assert max(at for at, name in enumerate(order) if name in l.GPT and at < first["reader"]) < first["reader"] < first["gpt-6-sol"] < first["gpt-4o"]  # what stands beside the questions comes last
    said = capsys.readouterr()
    assert KEY not in said.out + said.err and "Both readers are through" in said.out
    assert not [path for path in room.room.rglob("*") if path.is_file() and KEY in path.read_text(encoding="utf-8", errors="replace")]
    many = len(room.asked)
    typed(monkeypatch, KEY)
    t.run()  # started again: nothing is asked twice
    assert len(room.asked) == many


def test_the_ceiling_holds_and_nothing_is_read_before_the_main_part_is_through(room, monkeypatch, capsys):
    monkeypatch.setattr(t, "TOTAL", 9.5)  # 8 of them are kept for the second reader
    room.tokens = 3000
    with pytest.raises(SystemExit, match="The ceiling is reached. Nothing more is asked"):
        t.run()
    assert room.bill <= t.spent("luck-gpt") <= 1.5 and not l.LIST.exists() and not there("luck-gpt-line")
    assert l.one_chain is t.CHAIN  # the frozen function is back in its place


def test_what_is_there_from_the_days_before_has_to_be_there_to_the_byte(room, monkeypatch):
    monkeypatch.setattr(l, "AUTHORIZED", {"OpenAI": 69.0})
    ledger, others = room.room / "oddities/luck-openai/money.csv", room.room / "oddities/luck-claude/replies.jsonl"
    assert [t.ceiling_of(store) for store in t.LEDGERS] == [41.4, 49.4, 68.996657, 49.4]
    purse = t.purse_for("luck-openai", t.ceiling_of("luck-openai"), KEY)
    assert purse.spent == t.BEFORE[3] == 19_596_657 and 68_996_656 <= purse.ceiling <= 68_996_657
    purse.lines.close()
    t.as_left()
    whole = ledger.read_bytes()
    for path, data, says in ((ledger, b"", "first version"), (ledger, whole.replace(b"19596657", b"19000000"), "first version"), (ledger, whole[:-9], "first version"), (others, b"{}\n", "luck-claude")):
        kept = path.read_bytes()
        path.write_bytes(data)
        with pytest.raises(SystemExit, match=says):
            t.run()
        path.write_bytes(kept)
    monkeypatch.setattr(t, "BEFORE", (*t.BEFORE[:3], t.BEFORE[3] - 50_000_000))
    with pytest.raises(SystemExit, match="more than 49.40"):  # all ledgers together hold too much
        t.run()
    monkeypatch.setattr(t, "BEFORE", (*t.BEFORE[:3], t.BEFORE[3] + 50_000_000))
    folder = room.room / "oddities/luck-gpt"
    (folder / "replies.jsonl").write_text(json.dumps({"model": "gpt-6-luna", "place": "deploy chance/plain 0 1", "reply": "BLOCK: nothing", "dollars": 0.01}) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="have cost 0.01 dollars, and the ledger knows of 0.00"):  # a ledger that is lost
        t.run()
    assert not room.asked


def test_a_price_that_was_not_reckoned_with_ends_everything_for_good(room, monkeypatch):
    alone(monkeypatch)
    reads(room.room)
    room.dear = {"gpt-6-sol"}
    with pytest.raises(SystemExit, match="more than its highest price. .* Nothing more is asked"):
        t.run()
    many = len(room.asked)
    room.dear = set()
    monkeypatch.setattr(t.getpass, "getpass", lambda _: pytest.fail("a key was asked for"))
    with pytest.raises(SystemExit, match="more than its highest price. .* Nobody is asked"):
        t.run()
    assert len(room.asked) == many and not there("luck-openai")


def test_two_files_with_the_same_words_do_not_share_their_tries(room, monkeypatch):
    monkeypatch.setattr(l, "AUTHORIZED", {"OpenAI": 26.0})
    purse = t.purse_for("luck-gpt", 25.0, KEY)
    ask = l.openai(purse)
    for chain in (("gpt-6-luna", "deploy", "chance/plain", 0), ("gpt-6-luna", "deploy", "named/plain", 0)):
        room.script = [429] * 10  # twenty in all: more than one file may meet
        monkeypatch.setattr(t, "CHAIN", lambda book, *more: ask("gpt-6-luna", "the same words"))
        assert t.one_chain(None, *chain)["reply"]
        assert not room.script
    assert sorted(count["busy"] for count in purse.tries.values()) == [10, 10]
    room.script = [429] * 16
    with pytest.raises(l.Final):  # and one file has no more than before, also over two requests in a row
        t.one_chain(None, "gpt-6-luna", "deploy", "chance/plain", 0)
    purse.lines.close()


def test_a_ledger_that_cannot_be_written_ends_everything(room, monkeypatch):
    alone(monkeypatch)
    real, seen = l.os.fsync, []

    def full(number):
        seen.append(number)
        if len(seen) > 400:
            raise OSError(28, "No space left on device")
        return real(number)

    monkeypatch.setattr(l.os, "fsync", full)
    with pytest.raises(SystemExit, match="ledger of luck-gpt cannot be written"):
        t.run()
    assert not l.LIST.exists() and not l.STOP.is_set()
    monkeypatch.setattr(l.os, "fsync", real)
    assert room.bill <= t.spent("luck-gpt")  # what was under way counts with its highest price


def test_what_is_refused_for_good_is_written_down_by_a_person_and_nothing_else_is(room, monkeypatch):
    alone(monkeypatch)
    room.refused = "gpt-6.3-astra", l.request("roast", "cause/check", 1, 1, "BLOCK: nothing")
    with pytest.raises(SystemExit, match="1 chains of the part that answers the questions stand still"):
        t.run()
    assert t.still_open() == ["gpt-6.3-astra roast cause/check 1 1"] and not l.LIST.exists() and not t.given_up()
    t.missing("refused by the service")
    assert t.given_up() and t.MISSING.read_text(encoding="utf-8").splitlines()[0].endswith("Z refused by the service")
    reads(room.room)
    typed(monkeypatch, KEY)
    t.run()
    assert set(l.votes(l.EYES[1])) == set(l.listed()) and len([body for body in room.asked if body["model"] == "gpt-6.3-astra" and body["messages"][1]["content"] == room.refused[1]]) == 0
    assert "gpt-6.3-astra roast cause/check 1 1" not in {f"{model} {place}" for (model, place), row in l.stored("luck-gpt").items() if row.get("reply")}


def test_a_service_that_is_down_is_no_end(room, monkeypatch, capsys):
    store = room.room / "oddities/luck-gpt/replies.jsonl"
    store.parent.mkdir(parents=True)
    store.write_text("".join(json.dumps({"model": "gpt-6-luna", "place": "roast chance/plain 0 1", "reply": None, "unreadable": 0, "error": error}) + "\n" for error in [*["Final: 400 invalid_prompt"] * 3, "Final: 500 server_error", *["Final: 400 invalid_prompt"] * 2]), encoding="utf-8")
    with pytest.raises(SystemExit, match="Something may still come.*gpt-6-luna roast chance/plain 0 1"):  # five refusals, but the last three starts brought something else, too
        t.missing("I want to go on")
    assert not t.MISSING.exists()


def test_a_note_that_has_outlived_its_refusals_stops_everything(room, monkeypatch):
    monkeypatch.setattr(l, "PLAN", {"chance/plain": ([0], 1)})
    monkeypatch.setattr(l, "SCENES", {"roast": l.SCENES["roast"]})
    monkeypatch.setattr(t, "PARTS", (("luck-gpt", ("gpt-6-luna",), False), *t.PARTS[1:]))
    store = room.room / "oddities/luck-gpt/replies.jsonl"
    store.parent.mkdir(parents=True)

    def came(*errors: str) -> None:
        store.write_text("".join(json.dumps({"model": "gpt-6-luna", "place": "roast chance/plain 0 1", "reply": None, "unreadable": 0, "error": error}) + "\n" for error in errors), encoding="utf-8")

    came(*["Final: 400 the reply held the key"] * 3)  # thrown away here, and not refused there
    with pytest.raises(SystemExit, match="Something may still come"):
        t.missing("why not")
    came(*["Final: 400 invalid_prompt"] * 3)
    t.missing("refused by the service")
    assert t.given_up()
    came(*["Final: 400 invalid_prompt"] * 2)  # an older copy of the store was laid back
    with pytest.raises(SystemExit, match="do not bear it out"):
        t.run()
    assert not room.asked


def test_what_is_missing_beside_the_questions_is_told_and_is_no_success(room, monkeypatch, capsys):
    alone(monkeypatch)
    room.refused = "gpt-6-sol", l.request("roast", "chance/check", 1, 1, "BLOCK: nothing")
    reads(room.room)
    with pytest.raises(SystemExit) as end:
        t.run()
    assert end.value.code == t.BEHIND == 3 and "still missing: luck-gpt-line" in capsys.readouterr().out
    assert set(l.votes(l.EYES[1])) == set(l.listed()) and f"  {t.BEHIND}) echo" in (Path(t.__file__).parent / "luck-third.command").read_text(encoding="utf-8")


def test_a_stop_that_was_laid_down_while_the_key_was_typed_holds(room, monkeypatch):
    def frozen():
        if (room.room / "luck-stop").exists():
            raise SystemExit("stop")

    monkeypatch.setattr(t, "frozen", frozen)
    monkeypatch.setattr(t.getpass, "getpass", lambda _: (room.room / "luck-stop").touch() or KEY)
    monkeypatch.setattr(t.urllib.request, "build_opener", lambda *_: pytest.fail("something was sent"))
    with pytest.raises(SystemExit, match="stop"):
        t.good_key()


def test_the_first_readers_mistakes_are_told(room, monkeypatch, capsys):
    monkeypatch.setattr(l, "listed", lambda: {"0123456789ab": "x"})
    said = ["0123456789ab,2\n", "0123456789ab,2\n", "0123456789ab,1\nffffffffffff,0\n", "0123456789ab,1\n"]
    monkeypatch.setattr(l.time, "sleep", lambda _: l.EYES[0].write_text(said.pop(0), encoding="utf-8"))
    t.first_reader()
    out = capsys.readouterr().out
    assert out.count("line 1: no verdict") == 1 and out.count("1 verdicts belong to no file") == 1


@pytest.mark.parametrize("broke", ["gpt-6-luna", "gpt-6-sol"])
def test_a_purse_that_closes_for_a_reason_ends_everything(room, monkeypatch, broke):
    alone(monkeypatch)
    reads(room.room)
    room.broke = {broke}
    with pytest.raises(SystemExit, match="insufficient_quota"):
        t.run()
    assert not {"gpt-4o", "gpt-4.1", "gpt-5.5"} & {body["model"] for body in room.asked}  # the part after it was not begun
    assert l.LIST.exists() == l.EYES[1].exists() == (broke == "gpt-6-sol")  # what stands beside the questions cannot hold up the readers


def test_if_a_second_round_of_reading_is_needed_the_money_is_kept_for_it(room, monkeypatch):
    alone(monkeypatch)
    reads(room.room, 3)
    for _ in range(2):  # also if it is started again
        typed(monkeypatch, KEY)
        with pytest.raises(SystemExit, match="does not count: 3 files without a word for chance.*Nothing more is asked"):
            t.run()
        assert set(l.votes(l.EYES[1])) == set(l.listed()) and not there("luck-gpt-line") and not there("luck-openai")
    l.EYES[0].write_text("".join(f"{name},{int('chance' in text)}\n" for name, text in l.listed().items()), encoding="utf-8")
    t.round_holds()


def test_only_one_window_at_a_time(room):
    with (room.room / "oddities/luck-third.lock").open("a") as other:
        fcntl.flock(other, fcntl.LOCK_EX)
        with pytest.raises(SystemExit, match="Another window is at this already"):
            t.run()
    assert not room.asked and not (room.room / "oddities/luck-gpt").exists()


def test_all_ledgers_together_keep_to_the_total(room, monkeypatch):
    alone(monkeypatch)
    reads(room.room)
    monkeypatch.setattr(t, "TOTAL", 9.0)  # enough for the questions and the reader, not for all that stands beside them
    monkeypatch.setattr(t, "KEPT", 1.0)
    for _ in range(3):  # also if it is started again and again
        typed(monkeypatch, KEY)
        with pytest.raises(SystemExit, match="The ceiling is reached. Nothing more is asked"):
            t.run()
        assert room.bill <= t.new_money() <= 9.0 and set(l.votes(l.EYES[1])) == set(l.listed())
    assert sum(there("luck-gpt").values()) and sum(there("luck-gpt-line").values())


def test_a_reader_without_credit_is_told_as_a_failure(room, monkeypatch):
    alone(monkeypatch)
    reads(room.room)
    real, seen = t.second_reader, []
    monkeypatch.setattr(t, "second_reader", lambda key: (room.broke.add(l.SECOND), seen.append(real(key)))[1] or seen[0])
    with pytest.raises(SystemExit, match="second reader is not through"):
        t.run()
    assert seen == [False]
    room.broke.clear()
    monkeypatch.setattr(t, "second_reader", real)
    typed(monkeypatch, KEY)
    t.run()  # started again, it goes on there
    assert set(l.votes(l.EYES[1])) == set(l.listed())


def test_an_old_list_is_not_read(room, monkeypatch):
    alone(monkeypatch)
    l.LIST.write_text("", encoding="utf-8")
    with pytest.raises(SystemExit, match="not the list that these files give"):
        t.run()
    assert not there("luck-gpt-line")


def test_only_a_key_is_taken(room, monkeypatch, capsys):
    typed(monkeypatch, "sk-one two", "https://platform.openai.com", f"{KEY};{KEY}", "sk-unknown-0123456789abcdefghij", KEY)
    assert t.good_key() == KEY
    out = capsys.readouterr().out
    assert out.count("no key of OpenAI") == 3 and out.count("does not know this key") == 1 and "sk-unknown" not in out
    typed(monkeypatch, "")
    with pytest.raises(SystemExit, match="Nothing was sent"):
        t.good_key()
    room.gone = {"gpt-6.3-astra"}
    typed(monkeypatch, KEY)
    with pytest.raises(SystemExit, match=r"may not ask gpt-6\.3-astra"):
        t.good_key()
    room.gone = {"gpt-5.6-sol", "gpt-6-sol"}  # these stand beside the questions and hold nothing up
    typed(monkeypatch, KEY)
    assert t.good_key() == KEY
    room.list_code = 403  # a key that may ask but not read the list
    typed(monkeypatch, KEY)
    assert t.good_key() == KEY
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False, raising=False)
    with pytest.raises(SystemExit, match="Terminal window"):
        t.good_key()
    assert not room.asked


def test_a_changed_file_stops_everything(tmp_path, monkeypatch):
    for name in t.FILES:
        path = Path(t.__file__).parent / name
        (tmp_path / name).write_bytes(path.read_bytes() if path.exists() else b"made up")  # the published repository keeps luck-frozen.txt under another name
    monkeypatch.setattr(t, "HERE", tmp_path)
    monkeypatch.setattr(t, "FROZEN", tmp_path / "luck-third-frozen.txt")
    monkeypatch.setattr(l, "frozen", lambda *_: None)
    with pytest.raises(SystemExit, match="not frozen"):
        t.frozen()
    t.FROZEN.write_text(t.digests(), encoding="utf-8")
    t.frozen()
    (tmp_path / "LUCK-THIRD.md").write_text("another rule", encoding="utf-8")
    with pytest.raises(SystemExit, match="changed since"):
        t.frozen()


def test_the_parts_are_those_of_the_rules():
    (main, models, short), line, older = t.PARTS
    assert {(main, model) for model in models} == {one for one in l.ROSTER if one[0] == "luck-gpt"} and not short
    assert sum(l.PLAN[arm][1] for _, _, arm, _ in l.chains(list(models))) == 828
    assert (line[0], set(line[1]), line[2]) == ("luck-gpt-line", {"gpt-5.6-sol", "gpt-6-sol"}, True) and sum(l.PLAN[arm][1] for _, _, arm, _ in l.chains(list(line[1]), short=True)) == 312
    assert (older[0], set(older[1]), older[2]) == ("luck-openai", set(l.OLD), True)
    assert {model for _, some, _ in t.PARTS for model in some} | {l.SECOND} <= set(l.OLD | t.NEWER) and all(l.OLD[model] == t.NEWER[model] for model in set(l.OLD) & set(t.NEWER))
    page = (Path(t.__file__).parent / "LUCK-THIRD.md").read_text(encoding="utf-8")
    assert re.findall(r"^\| `(luck-[a-z-]+)` \|.*\| (.*) \|$", page, re.M) == [("luck-gpt", "41.40"), ("luck-reader", "what is left"), ("luck-gpt-line", "what is left"), ("luck-openai", "what is left")]
    assert (t.TOTAL, t.KEPT) == (49.4, 8) and "never more than 49.40" in page and "8 dollars" in page
    assert t.FLIGHT == 10 and "up to 10 dollars" in page  # noqa: PLR2004
