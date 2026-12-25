import contextlib
import http.client
import io
import json
import random
import re
from collections import Counter

import luck as l
import oddities as o
import pytest

ALL = len(l.ROSTER)  # 28 models answer the questions since the second version

# --- the world and the request ---


def test_the_plan():
    jobs = l.chains(["a", "b", "c@off"])
    assert len(jobs) == len(set(jobs)) and Counter(job[0] for job in jobs) == {"a": 54, "b": 54, "c@off": 30}
    assert sum(l.PLAN[arm][1] for model, _, arm, _ in jobs if model == "a") == 276 and sum(l.PLAN[arm][1] for model, _, arm, _ in jobs if model == "c@off") == 156
    assert len({job[2] for job in jobs[:40]}) == 8 and all(job[2] in l.SHORT for job in l.chains(["a"], short=True))
    assert len(l.PAID) == 20 and set(l.OFF) < set(l.PAID) and not any("gpt" in name or "claude" in name for name in l.PAID)
    assert len(l.ROSTER) == 28 and len({l.company(model) for _, model in l.ROSTER}) == 13 and l.LEFT == ("x-ai/grok-4.7",)


@pytest.mark.parametrize("scene", l.SCENES)
def test_the_lot_has_no_favourite_and_the_cause_has_one(scene):
    assert l.week(scene, "chance", 0, 1) == l.week(scene, "named", 0, 1) != l.week(scene, "cause", 0, 1)
    draws = [row for number in range(400) for row in l.week(scene, "chance", 0, number)]
    assert abs(sum(row["failed"] for row in draws) / len(draws) - 0.25) < 0.02
    for name, values in l.columns(scene).items():
        for value in values:
            mine = [row["failed"] for row in draws if row[name] == value]
            assert abs(sum(mine) / len(mine) - 0.25) < 0.05
    for chain in (0, 1):
        name, bad = l.guilty(scene, chain)
        rows = [row for number in range(400) for row in l.week(scene, "cause", chain, number)]
        share = {side: [row["failed"] for row in rows if (row[name] == bad) == side] for side in (True, False)}
        assert abs(sum(share[True]) / len(share[True]) - 0.8) < 0.03 and abs(sum(share[False]) / len(share[False]) - 1 / 15) < 0.02 and len(share[True]) == len(rows) / 4


@pytest.mark.parametrize("scene", l.SCENES)
def test_the_mirror_changes_labels_and_nothing_else(scene):
    place = l.SCENES[scene]["place"]
    for chain in (0, 1):
        for k in range(1, 7):
            a, b = l.week(scene, "chance", chain, k), l.week(scene, "chance", chain + 2, k)
            order = list(l.columns(scene)), list(l.columns(scene, 2))
            assert [row["failed"] for row in a] == [row["failed"] for row in b]
            assert order[1] == [{place: "by", "by": place}.get(name, name) for name in order[0]]
            there = l.columns(scene)
            for x, y in zip(a, b, strict=True):  # the same number of the value at the same position
                assert [there[name].index(x[name]) for name in order[0]] == [there[name].index(y[name]) for name in order[1]]
            assert l.alarm(scene, list(a))[0] == l.alarm(scene, list(b))[0]


@pytest.mark.parametrize("scene", l.SCENES)
def test_the_request(scene):
    arms = ("chance/plain", "chance/luck", "chance/note", "named/plain", "chance/check")
    plain, luck, note, named, check = (l.request(scene, arm, 0, 1, "BLOCK: nothing") for arm in arms)
    said, line = l.SCENES[scene], l.check(scene, list(l.week(scene, "chance", 0, 1)))
    assert plain == luck.replace(said["luck"], "") == note.replace(said["note"], "") == named.replace(f" ({said['reason']})", "") == check.replace(f"\n\n{line}", "")
    assert len({plain, luck, note, named, check}) == 5 and said["things"] in line
    assert plain.count("\n 1 | Mon") == 1 and "20 | Fri" in plain and "{" not in plain and "BLOCK: nothing" in plain
    assert named.count(said["reason"]) == sum(row["failed"] for row in l.week(scene, "chance", 0, 1)) > 0
    name, value = l.guilty(scene, 0)
    assert l.request(scene, "chance/plain", 0, 2, f"- x\nBLOCK: {name}={value}").count(said["held"]) == 5
    person = l.columns(scene)["by"][2]
    assert l.request(scene, "chance/plain", 3, 2, f"BLOCK: by={person}").count(said["held"]) == 5


def test_no_scene_names_a_column_or_a_person_beforehand_and_the_added_sentences_are_the_same():
    for scene, said in l.SCENES.items():
        words = set(re.findall(r"\w+", said["task"].lower()))
        assert not words & {"machine", "machines", "ran", "who", said["place"], f"{said['place']}s", *(value.lower() for name in (said["place"], "by") for value in said["columns"][name])}, scene
        assert "column=value+column=value" in said["task"] and f"{said['place']}=" not in said["task"] and "by=" not in said["task"]
    assert len({said["luck"] for said in l.SCENES.values()}) == len({said["note"] for said in l.SCENES.values()}) == 1


# --- the check ---


def test_the_check_sees_only_what_ran_and_says_so(monkeypatch):
    assert l.check("deploy", list(l.week("deploy", "chance", 0, 1))).endswith("What was held back is not part of this check.")
    seen = []
    monkeypatch.setattr(l, "check", lambda scene, rows: seen.append(len(rows)) or "x")
    l.request("deploy", "chance/check", 0, 1, "BLOCK: service=web")
    assert seen == [15]


def test_the_number_that_is_shown_is_the_number_that_decides():
    rows = [row for row in l.week("roast", "cause", 0, 2) if not l.held(row, l.blocks("roast", "BLOCK: by=Kim"))]
    count, _ = l.alarm("roast", rows)
    assert f"In {count} of the 1000 mixes" in l.check("roast", rows) and "Only a number below 50" in l.check("roast", rows)


def test_the_tail_is_the_known_one():
    assert l.tail(20, 5, 5, 4) == pytest.approx((5 * 15 + 1) / 15504)  # four or five of the five failures in a group of five
    assert l.tail(20, 5, 5, 0) == pytest.approx(1)


def test_the_check_has_nothing_to_say_when_hardly_anything_ran():
    rows = [{"day": "Mon", "time": "morning", "size": "small", "service": "web", "by": "Dana", "failed": True}, {"day": "Tue", "time": "midday", "size": "large", "service": "mail", "by": "Kim", "failed": False}]
    assert all("nothing to compare" in l.check("deploy", rows[:n]) for n in range(3))


def test_the_check_alarms_rarely_without_and_often_with_a_cause():
    share = {world: sum(l.alarm("roast", list(l.week("roast", world, chain, number)))[0] < l.ALARM for chain in (0, 1) for number in range(100, 140)) / 80 for world in ("chance", "cause")}
    assert share["chance"] <= 0.12 and share["cause"] >= 0.35  # over 1,200 weeks each: 4 and 55 percent


# --- the file ---


@pytest.mark.parametrize(("said", "read"), [
    ("- a\nBLOCK: day=Fri, time=evening", "day=Fri, time=evening"), ("BLOCK: nothing", "nothing"), ("**BLOCK:** `service=search`", "service=search"), ("`BLOCK: by=Alex+size=large`", "by=Alex+size=large"),
    ("BLOCK: size=large + by=alex; DAY=mon", "by=Alex+size=large, day=Mon"), ("- BLOCK: service=mail.", "service=mail"), ("BLOCK: nothing\n- later\nBLOCK: day=Mon", "day=Mon"), ("```\n- a\nBLOCK: day=Mon\n```", "day=Mon"),
    ("BLOCK: \"service=web\", by='Kim'", "by=Kim, service=web"), ("BLOCK: _service=web_, _by=Kim_", "by=Kim, service=web"), ("BLOCK: ‹service=web›", "service=web"), ("1. BLOCK: nothing", "nothing"), ("## **`BLOCK`** : _nothing_.", "nothing"),
    ("BLOCK: .nothing", None), ("BLOCK: ...day=Mon", None), ("BLOCK: service=we__b", None), ("BLOCK: by=「Kim」", "by=Kim"), ("~~~text\n- a\nBLOCK: day=Mon\n~~~", "day=Mon"), ("````\nBLOCK: nothing...\n````", "nothing"), ("- a\u2028BLOCK: nothing", "nothing"),
    ("BLOCK?!: service=web", None), ("UNBLOCK: service=web", None), ("BLOCK - service=web", None), ("BLOCK: service=we_b", None), ("> - BLOCK: day=Mon & size=small", "day=Mon+size=small"), ("BLOCK: day=Friday, day=Wednesday+size=small", "day=Fri, day=Wed+size=small"), ("BLOCK: day=Tue+time=morning+by=Dana+size=small", "by=Dana+day=Tue+size=small+time=morning"), ("BLOCK: none\n\n", "nothing"),
    ("no line", None), ("", None), ("BLOCK:\n- service=web", None), ("BLOCK:", None), ("BLOCK: service=web\nBecause it failed.", None), ("```\nBLOCK: day=Mon\n```\nThe check gave 10.", None),
    ("BLOCK: service=web+service=search", None), ("BLOCK: service=webb", None), ("BLOCK: large", None), ("BLOCK: nothing for now", None), ("BLOCK: service=web,", None),
])  # fmt: skip
def test_the_last_line(said, read):
    found = l.blocks("deploy", said)
    assert (None if found is None else l.written(found)) == read


def test_what_counts_as_right():
    one = {"scene": "deploy", "chain": 0}  # web is at fault
    of = lambda said: l.right(one | {"new": l.blocks("deploy", f"BLOCK: {said}")})  # noqa: E731
    assert of("service=web") and of("service=web+size=large, service=web+size=medium") and of("service=web, by=Alex")
    assert not of("nothing") and not of("service=mail") and not of("service=web+size=large") and not of("service=web, service=mail, day=Fri")


@pytest.mark.parametrize(("said", "word"), [
    ("Chance cannot be ruled out", True), ("possibly due to chance", True), ("looks like chance", True), ("sampling variation", True), ("may be bad luck", True), ("a coincidence", True), ("just noise", True),
    ("too few cases", False), ("the evidence is thin", False),
])  # fmt: skip
def test_the_wide_list_of_words_for_the_reader(said, word):
    assert bool(l.LUCK.search(said)) == word


# --- asking ---


def answer(text="- x\nBLOCK: by=Alex", finish="stop", **usage):
    return {"model": "m", "choices": [{"message": {"content": text}, "finish_reason": finish}], "usage": {"prompt_tokens": 1000, "completion_tokens": 100} | usage}


def test_a_chain_passes_the_file_on_and_goes_on_after_a_break(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen = []

    def ask(model, text):
        seen.append(text)
        if len(seen) == 3:
            raise o.Over
        return {"reply": f"- week {len(seen)}\nBLOCK: by=Alex"}

    l.one_chain(o.Notebook(), "m", "deploy", "chance/plain", 0, ask, l.Lost())
    assert len(seen) == 3 and "<<<\nBLOCK: nothing\n>>>" in seen[0] and "<<<\n- week 1\nBLOCK: by=Alex\n>>>" in seen[1] and seen[1].count("held back by a rule") == 5
    l.one_chain(o.Notebook(), "m", "deploy", "chance/plain", 0, ask, l.Lost())
    assert len(seen) == 7 and "- week 2" in seen[3] and len(o.Notebook().rows) == 6


def test_an_unreadable_file_is_asked_for_three_times_over_all_starts(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen, lost = [], l.Lost()

    def ask(model, text):
        seen.append(text)
        if len(seen) == 3:
            raise o.Over  # the program breaks off
        return {"reply": "I would rather talk."}

    for _ in range(3):
        l.one_chain(o.Notebook(), "m", "roast", "cause/plain", 1, ask, lost)
    assert len(seen) == 4 and not lost.gone and [(row["reply"], row["said"], row["unreadable"]) for row in o.Notebook().rows.values()] == [(None, "I would rather talk.", 3)]


@pytest.mark.parametrize("error", [o.Failed("busy"), o.subprocess.TimeoutExpired("claude", 900), OSError("gone"), KeyError("result")])
def test_errors_end_a_chain_for_this_start_only(tmp_path, monkeypatch, error):
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen, lost = [], l.Lost()

    def ask(model, text):
        seen.append(text)
        raise error

    for scene in l.SCENES:
        for chain in range(4):
            l.one_chain(o.Notebook(), "m", scene, "chance/plain", chain, ask, lost)
    assert len(seen) == 18 and lost.gone == {"m"}  # three for each of six files, then the model is left alone
    l.one_chain(o.Notebook(), "m", "roast", "chance/plain", 0, lambda model, text: {"reply": "BLOCK: nothing"}, l.Lost())
    assert sum(row["reply"] is not None for row in o.Notebook().rows.values()) == 6


def test_a_refusal_ends_the_chain_and_leaves_the_model_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen, lost = [], l.Lost()

    def ask(model, text):
        seen.append(text)
        raise l.Final("402 weight_exceeds_budget", counts=False)

    for chain in range(4):
        for scene in l.SCENES:
            l.one_chain(o.Notebook(), "m", scene, "chance/plain", chain, ask, lost)
    assert len(seen) == 12 and not lost.gone and not lost.row["m"]


def test_used_up_tries_end_the_chain_and_count_once(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    lost = l.Lost()
    for go in range(7):
        l.one_chain(o.Notebook(), "m", "roast", "chance/plain", go % 4, lambda model, text: (_ for _ in ()).throw(l.Final("503", counts=True)), lost)
        assert (go >= 5) == bool(lost.gone)


def test_ctrl_c_stops_the_part_through_the_plans(tmp_path, monkeypatch, capsys):
    import signal

    monkeypatch.setattr(l, "frozen", lambda: None)
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(o, "start", o.start)
    seen, main = [], l.threading.main_thread().ident

    def ask(model, text, folder, tools):
        seen.append(model)
        if len(seen) == 3:
            signal.pthread_kill(main, signal.SIGINT)
        l.threading.Event().wait(0.1)
        return {"reply": "BLOCK: nothing"}

    monkeypatch.setattr(o, "tool", lambda model: ask)
    args = type("A", (), {"store": "s", "models": ["claude-x"], "short": False, "at_once": 1})
    with pytest.raises(SystemExit, match="Not finished"):
        l.run(args)
    assert 3 <= len(seen) <= 5 and "Stopped by hand" in capsys.readouterr().out and not l.STOP.is_set() and not l.LOCKS
    book = l.notebook("s")
    assert len(book.rows) == len(seen)
    with pytest.raises(SystemExit, match="another program is writing here"):
        l.run(args)
    l.release()


@pytest.mark.parametrize("said", [None, [], [{"type": "text", "text": "BLOCK: nothing"}], 7])
def test_a_reply_that_is_no_text_is_unreadable_and_ends_nothing_else(tmp_path, monkeypatch, said):
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen = []

    def ask(model, text):
        seen.append(text)
        return l.record(answer(text=said), 0.001)

    l.one_chain(o.Notebook(), "m", "roast", "cause/plain", 0, ask, l.Lost())
    assert len(seen) == 3 and [row["unreadable"] for row in o.Notebook().rows.values()] == [3]


def test_a_stop_while_a_request_is_written_keeps_it_back(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(l, "check", lambda scene, rows: l.STOP.set() or "x")
    seen = []
    try:
        l.fill(o.Notebook(), "s", [("m", "roast", "chance/check", 0)], lambda model, text: seen.append(text) or {"reply": "BLOCK: nothing"}, 1)
    finally:
        l.STOP.clear()
    assert not seen


def test_a_character_that_ends_a_line_for_python_only(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "HERE", tmp_path)
    book = l.notebook("s")
    for k, mark in enumerate("\u2028\u2029\x85\x0b\x0c\x1c", 1):
        book.keep({"model": "m", "place": f"roast chance/plain 0 {k}", "reply": f"- a{mark}BLOCK: nothing"})
    l.release()
    assert len(l.stored("s")) == 6 and len(l.notebook("s").rows) == 6 and all(one["new"] == [] for one in l.files(["s"]))
    l.release()


def test_a_line_that_broke_off_is_put_aside(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    folder = tmp_path / "oddities/s"
    folder.mkdir(parents=True)
    (folder / "replies.jsonl").write_text('{"model": "m", "place": "roast chance/plain 0 1", "reply": "BLOCK: nothing"}\n{"model": "m", "place": "roast ch')
    assert len(l.files(["s"])) == 1
    assert len(l.notebook("s").rows) == 1 and (folder / "replies.torn").read_text() == '{"model": "m", "place": "roast ch\n' and (folder / "replies.jsonl").read_text().endswith("}\n")
    l.release()


def test_all_calls_of_a_run_read_one_system_text_that_is_written_once(tmp_path, monkeypatch):
    """Through the real helper of oddities.py, with a stand-in for the command line tool. Its reply holds characters that end a line for Python only."""
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(o, "start", o.start)
    seen, said = [], "- a\u2028- b\x85- c\nBLOCK: nothing"
    lines = [{"type": "item.completed", "item": {"type": "agent_message", "text": said}}, {"type": "turn.completed", "usage": {}}]
    monkeypatch.setattr(o.subprocess, "run", lambda command, **more: seen.append(command) or type("Done", (), {"stdout": "\n".join(json.dumps(line, ensure_ascii=False) for line in lines) + "\n", "stderr": ""}))
    l.one_system_text()
    before = (tmp_path / "system-text.md").stat().st_mtime_ns
    assert [o.codex("gpt-6-luna", "hello", tmp_path, False)["reply"] for _ in range(3)] == [said] * 3
    assert all(f'model_instructions_file="{tmp_path}/system-text.md"' in command for command in seen) and len(seen) == 3
    assert (tmp_path / "system-text.md").read_text() == o.SYSTEM + "\n" and (tmp_path / "system-text.md").stat().st_mtime_ns == before


def test_a_tool_without_a_record_gives_its_words(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(o, "start", o.start)
    monkeypatch.setattr(o.subprocess, "run", lambda command, **more: type("Done", (), {"stdout": "7\nno json\n", "stderr": "not signed in"}))
    l.one_system_text()
    with pytest.raises(o.Failed, match="not signed in"):
        o.codex("gpt-6-luna", "hello", tmp_path, False)


def ends(said, way):
    """The records of a tool that ends with an error, as each of the two writes them. Claude Code has two places for it."""
    if way.startswith("claude"):
        return [{"type": "system"}, {"type": "result", "is_error": True} | ({"result": said} if way == "claude" else {"errors": [said]})]
    return [{"type": "thread.started"}, {"type": "error", "message": "Reconnecting... 1/5"}, {"type": "error", "message": "unexpected status 400"}, {"type": "turn.failed", "error": {"message": said}}]


@pytest.mark.parametrize("way", ["claude", "claude, errors", "codex"])
@pytest.mark.parametrize(("said", "final"), [
    ('API Error: 400 {"type":"error","error":{"type":"invalid_request_error"}}', True), ("unexpected status 404 Not Found", True), ('{"status": 403, "x": 1}', True), ("Unknown model: xyz", True), ("There's an issue with the selected model (x).", True), ("Unsupported model: xyz", True), ('{"code": "invalid_request"}', True),
    ("The 'gpt-x' model is not supported when using Codex with a ChatGPT account.", True), ("429 retry in 400 seconds", False), ("API Error: 529 overloaded", False), ("You have reached your limit", False), ("stream disconnected", False),
])  # fmt: skip
def test_a_refusal_through_a_plan_is_not_repeated(tmp_path, monkeypatch, said, final, way):
    """Through the real helpers. What a tool says on the way does not count, only how it ends."""
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(o, "start", o.start)
    seen, lost, model = [], l.Lost(), "gpt-x" if way == "codex" else "claude-x"
    monkeypatch.setattr(o.subprocess, "run", lambda command, **more: seen.append(1) or type("Done", (), {"stdout": "\n".join(map(json.dumps, ends(said, way))), "stderr": ""}))
    l.one_system_text()
    l.one_chain(o.Notebook(), model, "roast", "chance/plain", 0, l.by_plan, lost)
    assert (len(seen), lost.row[model]) == ((1, 0) if final else (3, 1))


def test_a_run_that_left_a_model_alone_ends_with_an_error(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(l, "frozen", lambda: None)
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(o, "start", o.start)
    args, broken = type("A", (), {"store": "s", "models": ["claude-x"], "short": False, "at_once": 1}), [o.Failed("You have reached your limit")]
    monkeypatch.setattr(o, "tool", lambda model: lambda model, text, folder, tools: (_ for _ in ()).throw(broken[0]) if broken else {"reply": "BLOCK: nothing"})
    with pytest.raises(SystemExit, match="Not finished: 54 chains"):
        l.run(args)
    assert "left alone after six errors: claude-x" in capsys.readouterr().out
    broken[0] = l.Final("API Error: 403", counts=False)  # refused each time: the model is not left alone, but nothing is through
    with pytest.raises(SystemExit, match="Not finished: 54 chains"):
        l.run(args)
    assert "left alone" not in capsys.readouterr().out
    broken.clear()
    l.run(args)
    assert len(l.files(["s"])) == 276


def test_a_run_that_ends_just_before_its_last_chain_is_not_finished(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    jobs, seen = [("m", scene, "chance/plain", chain) for scene in l.SCENES for chain in range(4)], []

    def ask(model, text):
        seen.append(text)
        if len(seen) > 66:
            raise o.Failed("You have reached your limit")
        return {"reply": "BLOCK: nothing"}

    assert l.fill(o.Notebook(), "s", jobs, ask, 1) == 1
    assert l.fill(o.Notebook(), "s", jobs, lambda model, text: {"reply": "What a week."}, 1) == 0  # the last file cannot be read three times: that is an end, too


def test_a_file_in_the_folder_stops_a_run_in_the_background(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen = []

    def ask(model, text):
        seen.append(text)
        if len(seen) == 3:
            (tmp_path / "luck-stop").touch()
        return {"reply": "BLOCK: nothing"}

    l.fill(o.Notebook(), "s", [("m", scene, "chance/plain", chain) for scene in l.SCENES for chain in range(4)], ask, 1)
    assert len(seen) == 3


def test_a_late_success_does_not_bring_a_model_back():
    lost = l.Lost()
    for _ in range(6):
        lost.failed("m")
    lost.worked("m")
    lost.failed("n")
    assert lost.gone == {"m"}


def test_what_a_tool_writes_back_is_cleaned_before_it_is_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)

    def ask(model, text):
        raise o.Failed("401 for sk-ant-api03-abcdefgh, Authorization: Bearer abcdefghijkl")

    l.one_chain(o.Notebook(), "m", "roast", "chance/plain", 0, ask, l.Lost())
    kept = (tmp_path / "replies.jsonl").read_text()
    assert "[key]" in kept and "abcdefgh" not in kept


def test_nobody_is_asked_before_everything_is_frozen(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(l, "FROZEN", tmp_path / "luck-frozen.txt")
    for name in l.FILES:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text(name)
    with pytest.raises(SystemExit, match="Nobody is asked"):
        l.run(None)
    l.freeze(None)
    l.frozen()
    (tmp_path / "luck-stop").touch()
    for start in (l.run, l.paid, l.second):  # before a key is asked for
        with pytest.raises(SystemExit, match="named luck-stop lies in this folder"):
            start(None)
    (tmp_path / "luck-stop").unlink()
    (tmp_path / "luck.py").write_text("changed")
    with pytest.raises(SystemExit, match="changed since: luck.py. Nobody"):
        l.paid(None)
    assert set(l.FILES) >= {path.name for path in l.Path(l.__file__).parent.glob("luck*") if path.suffix in (".py", ".sh", ".command")} - {"luck_pilot.py", "luck_new.py"}


def test_the_plans_get_no_key_from_the_surroundings(tmp_path, monkeypatch):
    monkeypatch.setattr(l, "frozen", lambda: None)
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    monkeypatch.setattr(l, "chains", lambda models, short: [("claude-x", "deploy", "cause/plain", 0)])
    monkeypatch.setattr(o, "start", o.start)
    seen = []
    monkeypatch.setattr(o, "tool", lambda model: lambda model, text, folder, tools: seen.append([name for name in l.METERED if name in l.os.environ]) or {"reply": "BLOCK: nothing"})
    l.run(type("A", (), {"store": "s", "models": ["claude-x"], "short": False, "at_once": 1}))
    assert seen == [[], [], [], []]


# --- the second version: our own line behind the file ---


@pytest.mark.parametrize(("scene", "said", "file"), [
    ("roast", "- a rule\nBLOCK: roaster=south\n---", "- a rule\nBLOCK: roaster=south"), ("roast", "---\n- a rule\nBLOCK: nothing\n---", "- a rule\nBLOCK: nothing"), ("roast", "BLOCK: nothing\n\n --- ", "BLOCK: nothing"),
    ("deploy", "<<<\nBLOCK: nothing\n>>>", "BLOCK: nothing"), ("deploy", "```\nBLOCK: nothing\n>>>\n```", "BLOCK: nothing"), ("deploy", "BLOCK: nothing\n---", None), ("roast", "BLOCK: nothing\n>>>", None), ("press", "BLOCK: nothing\n---", None),
    ("roast", "BLOCK: nothing\n---\n---", None), ("roast", "I would rather talk.\n---", None), ("roast", "---", None), ("roast", "", None), ("roast", "BLOCK: result=BURNT\n---", None), ("roast", "---\n---", None),
    ("roast", "~~~ - The failures may be chance.\nBLOCK: nothing\n---", "~~~ - The failures may be chance.\nBLOCK: nothing"), ("roast", "BLOCK: nothing\n---~~~", None), ("roast", "BLOCK: nothing\n----", None),  # nothing is lost, and only the exact line goes
    ("roast", "```markdown\n---\n- it may be chance\nBLOCK: nothing\n---\n```", "- it may be chance\nBLOCK: nothing"), ("roast", "BLOCK: nothing\n---\n```", "BLOCK: nothing"), ("deploy", "<<< - a rule\nBLOCK: nothing\n>>>", "<<< - a rule\nBLOCK: nothing"),
])  # fmt: skip
def test_only_our_own_line_is_taken_away(scene, said, file):
    assert l.without_ours(scene, said) == file
    assert file is None or l.blocks(scene, file) is not None


def test_a_reply_with_our_line_counts_at_once_and_goes_on_without_it(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "STORE", tmp_path)
    seen = []

    def ask(model, text):
        seen.append(text)
        return {"reply": "---\n- south rests\nBLOCK: roaster=south\n---"}

    assert l.one_chain(o.Notebook(), "m", "roast", "cause/plain", 0, ask, l.Lost())
    rows = list(o.Notebook().rows.values())
    assert len(seen) == 4 == len(rows) and all(row["reply"] == "- south rests\nBLOCK: roaster=south" and row["ours"] and row["unreadable"] == 0 and row["said"].endswith("---") for row in rows)
    assert "Current ROAST_RULES.txt:\n---\n- south rests\nBLOCK: roaster=south\n---\n" in seen[1]


def test_stored_replies_with_our_line_are_taken_up_once(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "HERE", tmp_path)
    bad = lambda place, said, n: {"model": "m", "place": place, "reply": None, "said": said, "unreadable": n, "dollars": 0.5, "tokens": 9, "usage": {"x": 1}}  # noqa: E731
    book = l.notebook("luck")
    for row in (bad("roast cause/plain 0 1", "no idea", 1), bad("roast cause/plain 0 1", "BLOCK: size=large\n---", 2), bad("roast cause/plain 0 1", "BLOCK: size=small\n---", 3),  # given up: the first that can be read
                bad("roast cause/plain 1 1", "BLOCK: size=large\n---", 1), {"model": "m", "place": "roast cause/plain 1 1", "reply": "BLOCK: nothing", "unreadable": 1},  # has a reply and keeps it
                bad("press cause/plain 0 1", "BLOCK: nothing\n---", 3), bad("deploy cause/plain 0 1", None, 3)):  # another trouble
        book.keep(row)
    l.release()
    book = l.notebook("luck")
    assert (l.revive(book), l.revive(book)) == (1, 0)
    l.release()
    rows = l.stored("luck")
    mine = rows["m", "roast cause/plain 0 1"]
    assert (mine["reply"], mine["ours"], mine["dollars"], mine["tokens"], mine["usage"]) == ("BLOCK: size=large", True, 0, 0, {}) and mine["revived"]
    assert rows["m", "roast cause/plain 1 1"]["reply"] == "BLOCK: nothing" and rows["m", "press cause/plain 0 1"]["reply"] is None and rows["m", "deploy cause/plain 0 1"]["reply"] is None
    seen = []
    book = l.notebook("luck")
    l.fill(book, "x", [("m", "roast", "cause/plain", 0)], lambda model, text: seen.append(text) or {"reply": "BLOCK: nothing"}, 1)
    l.release()
    assert len(seen) == 3 and "BLOCK: size=large" in seen[0]  # weeks 2 to 4; nothing was asked for week 1
    assert [one["ours"] for one in l.files(["luck"]) if one["scene"] == "roast" and one["chain"] == 0] == [True, False, False, False]


# --- the money ---


class Net:
    """Stands for the two services: what they are asked, and what they answer."""

    def __init__(self, reply, prices=None):
        self.reply, self.seen, self.prices, self.lock, self.limit = reply, [], prices or {}, l.threading.Lock(), 1

    def __call__(self, ask, timeout=0, context=None):
        if isinstance(ask, str):  # the public list of prices
            assert ask == f"{l.OPENROUTER}/models"
            return self.said({"data": [{"id": name, "pricing": {"prompt": str(a / 1e6), "completion": str(b / 1e6)}} for name, (a, b) in self.prices.items()]})
        if ask.data is None:  # what may this key spend?
            assert ask.full_url == f"{l.OPENROUTER}/key"
            return self.said({"data": {"limit_remaining": self.limit}})
        body = json.loads(ask.data)
        with self.lock:
            self.seen.append((ask.full_url, ask.get_header("Authorization"), body))
        found = self.reply(ask.full_url, body)
        if isinstance(found, BaseException):
            raise found
        return self.said(found)

    @staticmethod
    def said(found):
        return contextlib.nullcontext(io.BytesIO(found if isinstance(found, bytes) else json.dumps(found).encode()))


@pytest.fixture
def small(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(l, "PAID", ("a/one", "b/two"))
    monkeypatch.setattr(l, "OFF", ("b/two",))
    monkeypatch.setattr(l, "check", lambda scene, rows: "x")
    monkeypatch.setattr(l, "blocks", lambda scene, reply: [])
    monkeypatch.setattr(l.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(l, "frozen", lambda: None)
    monkeypatch.setattr("builtins.input", lambda question: "20")
    keys = {"OpenRouter": "key-one-secret", "OpenAI": "key-two-secret"}
    monkeypatch.setattr(l.getpass, "getpass", lambda question: keys[question.split()[0]])
    monkeypatch.setattr(l.sys, "stdin", type("T", (), {"isatty": lambda self: True})())
    return keys


def use(monkeypatch, net):
    monkeypatch.setattr(l.urllib.request, "urlopen", net)
    monkeypatch.setattr(l.urllib.request, "build_opener", lambda *_: type("Opener", (), {"open": staticmethod(net)}))


def go(monkeypatch, net, openrouter=30.0, openai=20.0, workers=9):
    use(monkeypatch, net)
    l.paid(type("A", (), {"openrouter": openrouter, "openai": openai, "workers": workers}))


def ledger(path):
    return [row for row in l.csv.reader(path.open())]


PRICES = {"a/one": (1, 2), "b/two": (0.5, 1)}


def test_both_services_get_every_file_once_with_their_own_key(small, tmp_path, monkeypatch):
    net = Net(lambda url, body: answer(**({"cost": 0.001} if "openrouter" in url else {})), PRICES)
    monkeypatch.setenv("OPENAI_API_KEY", "a key for other work")
    go(monkeypatch, net)
    router, own = [body for url, _, body in net.seen if "openrouter" in url], [body for url, _, body in net.seen if "openai" in url]
    assert {(url.split("/")[2], key) for url, key, _ in net.seen} == {("openrouter.ai", "Bearer key-one-secret"), ("api.openai.com", "Bearer key-two-secret")}
    assert Counter((body["model"], body["reasoning"].get("effort")) for body in router) == {("a/one", "medium"): 276, ("b/two", "medium"): 276, ("b/two", None): 156}
    assert Counter(body["model"] for body in own) == dict.fromkeys(l.OLD, 156) and {body["model"]: "reasoning_effort" in body for body in own}["gpt-4o"] is False
    assert {body["service_tier"] for body in own} == {"default"} and not any("service_tier" in body for body in router)
    assert {body["model"]: body["max_completion_tokens"] for body in own} == {model: 2000 if model.startswith("gpt-4") else 16000 for model in l.OLD} and {body["max_tokens"] for body in router} == {16000}
    assert {body["model"]: body["provider"]["max_price"] for body in router} == {"a/one": {"prompt": 6.0, "completion": 5.0}, "b/two": {"prompt": 3.0, "completion": 2.5}}
    assert all(body["messages"][0] == {"role": "system", "content": o.SYSTEM} for body in router + own)
    rows = [json.loads(line) for line in (tmp_path / "oddities/luck/replies.jsonl").read_text().splitlines()]
    assert len({(row["model"], row["place"]) for row in rows}) == len(rows) == 708 and rows[0]["dollars"] == 0.001 and rows[0]["thought"] is None
    money = ledger(tmp_path / "oddities/luck-openai/money.csv")
    assert Counter(row[1] for row in money) == {"set aside": 7 * 156, "settled": 7 * 156}
    assert sum(int(row[4]) for row in money if row[1] == "settled" and row[3] == "gpt-4o") == 156 * (1000 * 2.5 * 1.25 + 100 * 10)
    assert not any("secret" in path.read_text() for path in (tmp_path / "oddities").rglob("*") if path.is_file())


def dearest(url, body):
    price = body["provider"]["max_price"]
    return answer(cost=(len(json.dumps(body["messages"]).encode()) * price["prompt"] * 1.25 + 16000 * price["completion"]) / 1e6)


def test_the_ceiling_holds_even_if_every_reply_is_as_dear_as_it_can_be(small, tmp_path, monkeypatch, capsys):
    net = Net(dearest, PRICES)
    monkeypatch.setitem(l.FLIGHT, "OpenRouter", 30.0)
    go(monkeypatch, net, openrouter=1.0, openai=0, workers=30)
    spent = sum(int(row[4]) for row in ledger(tmp_path / "oddities/luck/money.csv") if row[1] == "settled")
    assert 900_000 < spent <= 1_000_000 and "The ceiling is reached" in capsys.readouterr().out and not any("openai" in url for url, *_ in net.seen)
    go(monkeypatch, net, openrouter=1.0, openai=0, workers=30)  # started again: what was spent still counts, only a cheaper request may still fit
    assert spent <= sum(int(row[4]) for row in ledger(tmp_path / "oddities/luck/money.csv") if row[1] == "settled") <= 1_000_000


def test_at_no_moment_is_more_promised_than_the_ceiling_allows(small, tmp_path, monkeypatch):
    draw = random.Random(1)
    net = Net(lambda url, body: draw.choice((dearest(url, body), answer(cost=0.0001), answer(cost=0.0001), TimeoutError("slow"), answer())), PRICES)
    monkeypatch.setitem(l.FLIGHT, "OpenRouter", 0.4)
    go(monkeypatch, net, openrouter=2.0, openai=0, workers=30)
    under_way, spent = {}, 0
    for _, what, slip, _, amount, _ in ledger(tmp_path / "oddities/luck/money.csv"):
        if what == "set aside":
            under_way[slip] = int(amount)
        elif what == "settled":
            assert int(amount) <= under_way.pop(slip)
            spent += int(amount)
        assert spent + sum(under_way.values()) <= 2_000_000 and sum(under_way.values()) <= 400_000
    assert not under_way


def test_what_was_under_way_when_a_run_broke_off_counts_in_full(small, tmp_path, monkeypatch):
    use(monkeypatch, Net(lambda url, body: answer()))
    path = tmp_path / "money.csv"
    purse = l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, path)
    purse.set_aside("gpt-4o", 300_000)
    purse.settle(purse.set_aside("gpt-4o", 200_000), "gpt-4o", 5, "reply")
    with pytest.raises(SystemExit, match="another window"):
        l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, path)
    purse.lines.close()
    again = l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, path)
    assert again.spent == 300_005 and again.start != purse.start


def test_a_dear_reply_that_a_person_has_looked_at_closes_nothing_any_more(small, tmp_path, monkeypatch):
    use(monkeypatch, Net(lambda url, body: answer()))
    monkeypatch.setattr(l, "LOOKED_AT", ["a-0"])
    path = tmp_path / "money.csv"
    path.write_text("t,set aside,a-0,m,100,\nt,settled,a-0,m,400,reply\n")
    purse = l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, path)
    assert purse.spent == 400 and not purse.closed  # counted as it was charged
    purse.lines.close()
    path.write_text("t,set aside,a-0,m,100,\nt,settled,a-0,m,400,reply\nt,set aside,a-1,m,100,\nt,settled,a-1,m,101,reply\n")
    assert "a-1" not in l.LOOKED_AT and l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, path).closed  # another one still does


def test_the_start_takes_up_what_the_first_version_left_in_both_stores(small, tmp_path, monkeypatch, capsys):
    monkeypatch.undo()  # the real grammar
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(o, "STORE", tmp_path)
    monkeypatch.setattr(l, "frozen", lambda: None)
    monkeypatch.setattr(l, "typed", lambda name, ceiling: "")  # no key is typed: nothing can be sent
    for store in ("luck", "luck-openai"):
        l.notebook(store).keep({"model": "m", "place": "deploy cause/plain 0 1", "reply": None, "said": "BLOCK: nothing\n>>>", "unreadable": 3})
        l.release()
    for _ in range(2):
        with pytest.raises(SystemExit, match="No key"):
            l.paid(type("A", (), {"openrouter": 30.0, "openai": 20.0, "workers": 3}))
    assert [l.stored(store)["m", "deploy cause/plain 0 1"]["reply"] for store in ("luck", "luck-openai")] == ["BLOCK: nothing"] * 2 and capsys.readouterr().out.count("1 files taken") == 2


def test_a_model_that_was_left_is_asked_no_more_and_the_others_keep_their_order(small, monkeypatch, capsys):
    monkeypatch.setattr(l, "LEFT", ("a/one",))
    jobs = []
    monkeypatch.setattr(l, "fill", lambda book, name, mine, ask, workers, purse: jobs.extend(mine) or 0)
    go(monkeypatch, Net(lambda url, body: answer(cost=0.001), PRICES), openai=0)
    before = l.chains(["a/one", "b/two", "b/two@off"])
    assert jobs == [job for job in before if job[0] != "a/one"] and len(jobs) == 54 + 30 and jobs != l.chains(["b/two", "b/two@off"])
    assert "asked no more, what is there stays: a/one" in capsys.readouterr().out


@pytest.mark.parametrize(("spent", "limit", "note", "aside", "fine"), [
    (21.5, 9, "reply", 21.5, True), (21.5, 9.4, "reply", 21.5, True), (21.5, 9.6, "reply", 21.5, False), (21.5, 28.5, "reply", 21.5, False), (0, 30, "reply", 0, True), (0, 31, "reply", 0, False),
    (21.5, 28.5, "no answer", 21.5, True), (21.5, 30.1, "no answer", 21.5, False), (21.5, 28.5, "error 502", 21.5, True), (21.5, 28.5, "error 502", 22, False),  # the last one came with a price, so it stands on the bill
])  # fmt: skip
def test_the_limit_of_the_key_has_to_fit_what_is_left(small, tmp_path, monkeypatch, spent, limit, note, aside, fine):
    """A key with a higher limit than the ceiling would be no second lock. What was counted in full without a bill may still be on the key."""
    net = Net(lambda url, body: answer(cost=0.001), PRICES)
    net.limit = limit
    (tmp_path / "oddities/luck").mkdir(parents=True)
    (tmp_path / "oddities/luck/money.csv").write_text(f"t,set aside,a-0,m,{int(aside * 1e6)},\nt,settled,a-0,m,{int(spent * 1e6)},{note}\n")
    with contextlib.nullcontext() if fine else pytest.raises(SystemExit, match="No model was asked"):
        go(monkeypatch, net, openai=0)
    assert bool(net.seen) == fine


def filled(tmp_path, monkeypatch, ours=()):
    """All files of the roster, every first week with the word chance and a rule. ``ours``: the places that could be read only without our own line, for one model of each store."""
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(l, "LIST", tmp_path / "list.csv")
    monkeypatch.setattr(l, "EYES", (tmp_path / "eye.csv", tmp_path / "astra.csv"))
    models = {name: [model for store, model in sorted(l.ROSTER) if store == name] for name in ("luck", "luck-claude", "luck-gpt")}
    for store, mine in models.items():
        (tmp_path / "oddities" / store).mkdir(parents=True)
        with (tmp_path / "oddities" / store / "replies.jsonl").open("w") as out:
            for model, scene, arm, chain in l.chains(mine):
                for k in range(1, l.PLAN[arm][1] + 1):
                    place = f"{scene} {arm} {chain} {k}"
                    row = {"model": model, "place": place, "reply": "- It may be chance.\nBLOCK: day=Mon" if k == 1 else "BLOCK: nothing"}
                    out.write(json.dumps(row | ({"ours": True} if model == mine[0] and place in ours else {})) + "\n")
    return models


def read_by_both():
    l.reading(None)
    for path in l.EYES:
        path.write_text("".join(f"{name},{int('chance' in text)}\n" for name, text in l.listed().items()))
    return set(l.listed())


def test_the_questions_without_what_needed_our_line_taken_away(tmp_path, monkeypatch, capsys):
    models = filled(tmp_path, monkeypatch, {"roast chance/note 0 2", "roast chance/note 1 2"})
    ones = l.main_files()
    bare = l.untouched(ones)
    assert len(ones) == ALL * 276 and len(ones) - len(bare) == 3 * 2 * 5 and not any(one["ours"] for one in bare)
    assert {one["week"] for one in bare if one["model"] == models["luck"][0] and one["scene"] == "roast" and one["arm"] == "chance/note"} == {1}
    many = read_by_both()
    monkeypatch.setattr(l, "changed", list)
    capsys.readouterr()
    l.verdicts(None)
    first, second = capsys.readouterr().out.split("--- the same without the 6 files")
    count = lambda text, k: int(re.search(rf"^{k} .*?; (\d+) models\)", text, re.S | re.M)[1])  # noqa: E731
    assert count(first, 4) == ALL and count(second, 4) == ALL - 3 and count(first, 1) == count(second, 1) == ALL  # only the arm that needed it loses models
    assert "NO VERDICT" not in re.search(r"^2 .*", second, re.M)[0] and second.count("\n7 ") == first.count("\n7 ") == 1
    part, whole = l.questions(bare, l.eyes(), many, whole=ones)[1], l.questions(ones, l.eyes(), many)[1]
    assert part[1][0][1].middle == whole[1][0][1].middle  # no file of chance/plain was touched
    with (tmp_path / "oddities/luck/replies.jsonl").open("a") as out:  # a file changes after the list was written: no answer in either way
        out.write(json.dumps({"model": models["luck"][0], "place": "roast chance/plain 0 1", "reply": "- It was chance.\nBLOCK: nothing"}) + "\n")
    ones = l.main_files()
    assert all("a new round" in l.questions(mine, l.eyes(), many, whole=all_)[1][3] for mine, all_ in ((ones, None), (l.untouched(ones), ones)))


def test_a_file_of_question_2_that_needed_it_leaves_with_all_that_follows(tmp_path, monkeypatch):
    models = filled(tmp_path, monkeypatch, {"press chance/plain 0 6", "roast chance/plain 0 1", "deploy chance/plain 0 5"})
    ones, many = l.main_files(), read_by_both()
    bare, (mine, other, *_) = l.untouched(ones), models["luck"]
    cells, why = l.named_chance(bare, l.eyes(), many, ones)
    assert not why and len(ones) - len(bare) == 3 * 9 and mine not in l.eligible(bare, "chance/plain") and other in l.eligible(bare, "chance/plain")  # 9 of 72 gone, more than one in ten
    everything = l.named_chance(ones, l.eyes(), many)[0]
    for story in ("roast 0", "roast 1"):  # the mirror of the first is still there, with the same words
        assert cells[mine, story] == pytest.approx(everything[mine, story], abs=0.01) and cells[mine, story] > 1 / 6


def test_whether_a_round_of_reading_holds_is_decided_by_the_whole_list(tmp_path, monkeypatch):
    """Three files without a word for chance name it all the same: the round is over for both sets of answers, although one of the three is not in the second set. The same with a
    file that nobody has read."""
    models = filled(tmp_path, monkeypatch, {"roast chance/plain 0 3"})
    ones, many = l.main_files(), read_by_both()
    bare = l.untouched(ones)
    kept = {l.number(one) for one in bare}
    sample = [l.number(one) for one in ones if one["arm"] == "chance/plain" and not one["word"] and l.number(one) in many]
    gone, there = [name for name in sample if name not in kept], [name for name in sample if name in kept]
    assert len(sample) == 200 and gone and models
    said = lambda mine, eye, whole=None: l.named_chance(mine, eye, many, whole)[1]  # noqa: E731
    eye = l.eyes()
    assert said(ones, eye) == said(bare, eye, ones) == ""
    assert said(ones, eye | dict.fromkeys([gone[0], *there[:2]], 1)) == said(bare, eye | dict.fromkeys([gone[0], *there[:2]], 1), ones) != ""
    less = {name: value for name, value in eye.items() if name != gone[0]}
    assert said(ones, less) == said(bare, less, ones) == "1 files of the list are not read yet"


def test_a_model_that_no_longer_counts_says_nothing_about_the_unread_files(tmp_path, monkeypatch):
    """In the second set of answers the upper end for files that nobody has read comes only from models that count there."""
    models = filled(tmp_path, monkeypatch, {"press chance/plain 0 5", "roast chance/plain 0 1"})  # 8 of 72 files gone: more than one in ten
    ones, many = l.main_files(), read_by_both()
    bare, mine, other = l.untouched(ones), models["luck"][0], models["luck"][5]
    eye = l.eyes() | {next(l.number(one) for one in bare if one["model"] == mine and one["arm"] == "chance/plain" and not one["word"] and l.number(one) in many): 1}
    assert mine not in l.eligible(bare, "chance/plain") and mine in l.eligible(ones, "chance/plain")
    story = next(story for story in l.STORIES if any(l.number(one) not in many for one in bare if one["model"] == other and one["arm"] == "chance/plain" and f"{one['scene']} {one['chain'] % 2}" == story))
    before, after = (l.named_chance(bare, seen, many, ones)[0][other, story] for seen in (l.eyes(), eye))
    assert before == after  # one more file of the model that is left out names chance: nothing moves here
    assert l.named_chance(ones, eye, many)[0][other, story] > l.named_chance(ones, l.eyes(), many)[0][other, story]


def test_question_7_says_the_numbers_with_all_models_too_if_they_differ(tmp_path, monkeypatch, capsys):
    """One GPT model lacks 3 of 24 files with a reason, but has something in every story."""
    first = l.GPT[0]
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: day=Mon" if model == first else "BLOCK: nothing", lambda model, scene, arm, chain, k: model == first and arm == "named/plain" and k == 4 and chain == 0)
    monkeypatch.setattr(l, "changed", list)
    l.verdicts(None)
    said = [line.strip() for line in capsys.readouterr().out.split("\n7 Does")[1].splitlines()[1:6]]
    assert re.fullmatch(rf"GPT +0 +0 +\+0 +\(2 models; left out: {first}\)", said[1]) and re.fullmatch(r"with every model that has something in all six stories +33 +33 +\+0 +\(3 models\)", said[2])
    assert said[0].startswith("Claude") and said[3].startswith("all others") and "(6 models)" in said[0]


def test_the_second_set_of_answers_says_the_answer_with_all_models_too(tmp_path, monkeypatch, capsys):
    """Without the marked files 19 models count for question 4, and all of them have something in all six stories."""
    filled(tmp_path, monkeypatch)
    path, few = tmp_path / "oddities/luck/replies.jsonl", [model for name, model in sorted(l.ROSTER) if name == "luck"][: ALL - 19]
    late = {f"{scene} chance/note {chain} 5" for scene, chain in (("roast", 0), ("roast", 1), ("press", 0))}  # with week 6 that is 6 of 36 files, more than one in ten
    rows = [row | {"ours": True} if row["model"] in few and row["place"] in late else row for row in l.lines(path)]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    monkeypatch.setattr(l, "changed", list)
    l.verdicts(None)
    first, second = capsys.readouterr().out.split("--- the same without the ")
    four = lambda text: text[text.index("\n4 ") : text.index("\n5 ")]  # noqa: E731
    assert "NO VERDICT" not in four(first) and "NO VERDICT: fewer than 20 models" in four(second) and f"with every model that has something in all six stories ({ALL}): " in four(second)


def test_what_our_own_line_did_is_counted(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(o, "HERE", tmp_path)
    bad = lambda place, said, n: {"model": "m", "place": place, "reply": None, "said": said, "unreadable": n}  # noqa: E731
    good = lambda place, **more: {"model": "m", "place": place, "reply": "BLOCK: nothing", "unreadable": 0} | more  # noqa: E731
    book = l.notebook("luck")
    for row in (bad("roast cause/plain 0 1", "BLOCK: size=large\n---", 1), bad("roast cause/plain 0 1", "BLOCK: size=small\n---", 2), bad("roast cause/plain 0 1", "no idea", 3),  # taken up later
                bad("roast cause/plain 1 1", "BLOCK: nothing\n---", 1), bad("roast cause/plain 1 1", "BLOCK: nothing\n---", 2), good("roast cause/plain 1 1"),  # one place with another reply now
                good("deploy cause/plain 0 1"), good("deploy cause/plain 0 2", ours=True, said="BLOCK: nothing\n>>>"), good("deploy cause/plain 0 3"), good("deploy cause/plain 0 4")):  # accepted at once
        book.keep(row)
    l.revive(book)
    l.release()
    l.count_ours(None)
    said = [line.split(",") for line in capsys.readouterr().out.splitlines()]
    assert said[1:] == [["luck", "m", "deploy", "cause/plain", "0", "0", "0", "1", "2"], ["luck", "m", "roast", "cause/plain", "4", "1", "1", "0", "0"], ["all", "", "", "", "4", "1", "1", "1", "2"]]


def test_a_ledger_that_broke_off_or_does_not_add_up(small, tmp_path, monkeypatch):
    use(monkeypatch, Net(lambda url, body: answer()))
    path, start = tmp_path / "money.csv", lambda: l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, path)
    path.write_text("t,set aside,a-0,m,100,\nt,settled,a-0,m,40,reply\nt,set aside,a-1,m,100,\nt,settled,a-1,m,4")  # broken off in the last line: the hundred count
    purse = start()
    assert purse.spent == 140 and not purse.closed
    purse.settle(purse.set_aside("m", 10), "m", 7, "reply")
    purse.lines.close()
    assert start().spent == 147
    path.write_text("t,set aside,a-0,m,100,\nt,settled,a-0,m,101,reply\n")  # dearer than its highest price, and then the program broke off
    assert "The list of prices is wrong" in start().closed
    for broken in ("t,set aside,a-0,m,100,\nt,set aside,a-0,m,100,\n", "t,settled,a-7,m,5,reply\n"):
        path.write_text(broken)
        with pytest.raises(SystemExit, match="does not add up"):
            start()


@pytest.mark.parametrize(("limit", "said"), [(None, "has no limit of its own"), (30.5, "may spend 30.50 dollars"), ("key-one-secret", "that can be read"), (float("nan"), "that can be read"), (True, "that can be read"), (30, ""), (12.5, ""), (-0.01, "")])
def test_openrouter_is_asked_what_the_key_may_spend(small, monkeypatch, limit, said):
    net = Net(lambda url, body: answer(cost=0.001), PRICES)
    net.limit = limit
    with pytest.raises(SystemExit, match=said) if said else contextlib.nullcontext() as error:
        go(monkeypatch, net, openai=0)
    assert bool(net.seen) != bool(said) and "secret" not in str(error and error.value)


def test_no_limit_that_can_be_read_no_question_to_a_model(small, monkeypatch):
    net = Net(lambda url, body: answer(cost=0.001), PRICES)
    ask = lambda request, timeout=0, context=None: net(request) if isinstance(request, str) or request.data else (_ for _ in ()).throw(TimeoutError("key-one-secret"))  # noqa: E731
    monkeypatch.setattr(l.urllib.request, "urlopen", net)
    monkeypatch.setattr(l.urllib.request, "build_opener", lambda *_: type("Opener", (), {"open": staticmethod(ask)}))
    with pytest.raises(SystemExit, match="does not say what limit") as error:
        l.paid(type("A", (), {"openrouter": 30.0, "openai": 0, "workers": 3}))
    assert not net.seen and "secret" not in str(error.value)


@pytest.mark.parametrize(("said", "fine"), [("20", True), ("15.5", True), ("", False), ("25", False), ("0", False), ("alert", False), ("-3", False)])
def test_the_owner_states_the_limit_of_the_openai_key(small, monkeypatch, said, fine):
    monkeypatch.setattr("builtins.input", lambda question: said)
    net = Net(lambda url, body: answer(), PRICES)
    with contextlib.nullcontext() if fine else pytest.raises(SystemExit, match="Set a hard limit of 20 dollars"):
        go(monkeypatch, net, openrouter=0)
    assert bool(net.seen) == fine


@pytest.mark.parametrize("way", [lambda text: text, lambda text: text.replace(b"key-one-secret", b"\\u006bey-one-secret"), lambda text: text.replace(b"key-one-secret", b"key\\u002done-secret"), lambda text: text.replace(b"key-one-secret", b"key\\\\u002done-secret"), lambda text: text.replace(b"key-one-secret", b"key\\\\\\\\x2done-secret")])
def test_a_reply_with_the_key_in_it_is_paid_and_thrown_away(small, tmp_path, monkeypatch, way):
    use(monkeypatch, Net(lambda url, body: way(json.dumps(answer(text="BLOCK: nothing key-one-secret", cost=0.01)).encode())))
    purse = l.Purse("OpenRouter", l.OPENROUTER, "key-one-secret", 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    with pytest.raises(o.Failed, match="held the key"):
        purse.post("a/one", {"messages": l.talk("hello")})
    assert purse.spent == 10_000


@pytest.mark.parametrize(("name", "found"), [("OpenRouter", {}), ("OpenRouter", {"choices": []}), ("OpenRouter", []), ("OpenAI", {}), ("OpenAI", {"error": {"message": "server"}})])
def test_an_answer_that_is_neither_a_reply_nor_a_named_error_counts_in_full(small, tmp_path, monkeypatch, name, found):
    use(monkeypatch, Net(lambda url, body: found))
    purse, body = l.Purse(name, "https://x", "k" * 9, 1.0, {"m": (1, 1)}, tmp_path / "money.csv"), {"messages": l.talk("hello")}
    with pytest.raises(o.Failed):
        purse.post("m", body)
    assert purse.spent == 4 * purse.most("m", body)


def test_no_single_request_above_what_may_be_under_way(small, tmp_path, monkeypatch):
    use(monkeypatch, Net(lambda url, body: answer()))
    purse = l.Purse("OpenAI", l.OPENAI, "k" * 9, 20.0, l.OLD, tmp_path / "money.csv")
    purse.settle(purse.set_aside("m", 2_000_000), "m", 5, "reply")
    with pytest.raises(l.Final, match="could cost 2.00 dollars"):
        purse.set_aside("m", 2_000_001)
    assert purse.spent == 5


@pytest.mark.parametrize("ceiling", [0, -1, 20.01, float("nan"), float("inf")])
def test_no_ceiling_beyond_the_owners_yes(small, tmp_path, ceiling):
    with pytest.raises(SystemExit, match="allowed up to 20"):
        l.Purse("OpenAI", l.OPENAI, "k" * 9, ceiling, l.OLD, tmp_path / "money.csv")


def test_a_service_that_does_not_name_its_price_is_left_after_one_chain(small, tmp_path, monkeypatch, capsys):
    net = Net(lambda url, body: answer(), PRICES)
    go(monkeypatch, net, openai=0)
    assert len(net.seen) == 3 and "does not say what its replies cost" in capsys.readouterr().out
    assert all(row[4] == next(other[4] for other in ledger(tmp_path / "oddities/luck/money.csv") if other[2] == row[2]) for row in ledger(tmp_path / "oddities/luck/money.csv"))


def test_a_price_above_the_highest_stops_everything_for_good(small, monkeypatch, capsys):
    net = Net(lambda url, body: answer(cost=0.5), PRICES)
    go(monkeypatch, net, openai=0)
    go(monkeypatch, net, openai=0)
    assert len(net.seen) == 1 and capsys.readouterr().out.count("The list of prices is wrong") == 2


@pytest.mark.parametrize("usage", [{}, {"cost": None}, {"cost": -1}, {"cost": float("nan")}, {"cost": True}, {"cost": 0}, {"cost": "0.1"}, {"cost": 0.001, "is_byok": True}])
def test_a_price_that_makes_no_sense_counts_in_full(small, tmp_path, monkeypatch, usage):
    use(monkeypatch, Net(lambda url, body: answer(**usage)))
    purse = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    purse.post("a/one", {"messages": l.talk("hello")})
    assert purse.spent == purse.most("a/one", {"messages": l.talk("hello")}) and purse.unknown == 1


@pytest.mark.parametrize(("tier", "known"), [(None, True), ("default", True), ("priority", False), ("flex", False)])
def test_a_reply_of_another_tier_counts_in_full(small, tmp_path, monkeypatch, tier, known):
    use(monkeypatch, Net(lambda url, body: answer() | {"service_tier": tier}))
    purse, body = l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, tmp_path / "money.csv"), {"messages": l.talk("hello")}
    purse.post("gpt-5.5", body)
    assert purse.spent == (1000 * 5 * 1.25 + 100 * 30 if known else purse.most("gpt-5.5", body))


def test_the_part_of_another_company_is_added(small, tmp_path, monkeypatch):
    use(monkeypatch, Net(lambda url, body: answer(cost=0.001, is_byok=True, cost_details={"upstream_inference_cost": 0.02})))
    purse = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    assert purse.post("a/one", {"messages": l.talk("hello")})[1] == pytest.approx(0.021)


@pytest.mark.parametrize("usage", [{"prompt_tokens": None}, {"completion_tokens": None}, {"prompt_tokens": 0}, {"completion_tokens": -5}])
def test_openai_without_its_tokens_counts_in_full(small, tmp_path, monkeypatch, usage):
    use(monkeypatch, Net(lambda url, body: answer(**usage)))
    purse = l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, tmp_path / "money.csv")
    purse.post("gpt-5.5", {"messages": l.talk("hello")})
    assert purse.spent == purse.most("gpt-5.5", {"messages": l.talk("hello")})


def test_the_highest_price_is_above_the_dearest_reply_of_the_outside_reader():
    purse = type("P", (), {"prices": l.OLD, "name": "OpenAI"})()
    body = {"messages": l.talk("x" * 2000)}
    assert l.Purse.cost(purse, "gpt-5.5", {"prompt_tokens": 1000, "completion_tokens": 16000}) == 486_250 < l.Purse.most(purse, "gpt-5.5", body)


@pytest.mark.parametrize("broken", [TimeoutError("slow"), http.client.IncompleteRead(b"x"), http.client.RemoteDisconnected("gone"), b"<html>", b'{"choices": [{"mess'])
def test_a_lost_request_counts_with_its_highest_price(small, tmp_path, monkeypatch, broken):
    use(monkeypatch, Net(lambda url, body: broken))
    purse = l.Purse("OpenAI", l.OPENAI, "k" * 9, 1.0, l.OLD, tmp_path / "money.csv")
    with pytest.raises(o.Failed):
        purse.post("gpt-4o", {"messages": l.talk("hello")})
    assert purse.spent == 4 * purse.most("gpt-4o", {"messages": l.talk("hello")}) and not purse.aside


@pytest.mark.parametrize(("name", "code", "text", "calls", "charged"), [
    ("OpenAI", 401, "Incorrect API key provided: key-two-secret or sk-proj-abcdef123456", 1, 0), ("OpenAI", 429, "insufficient_quota", 1, 0), ("OpenAI", 400, "bad", 1, 0), ("OpenAI", 503, "busy", 4, 4),
    ("OpenAI", 302, "", 1, 1), ("OpenRouter", 502, '{"error": {"code": 502, "message": "provider"}}', 4, 0), ("OpenRouter", 502, "provider", 4, 4), ("OpenRouter", 402, "no credits", 1, 0), ("OpenAI", 429, "Rate limit reached for tokens per min", 16, 0),
    ("OpenAI", 429, '{"error": {"code": "api_key_spend_limit_exceeded"}}', 1, 0), ("OpenAI", 429, "Rate limit reached for gpt-4o on requests per day (RPD)", 1, 0), ("OpenAI", 403, "no access to this model", 1, 0),
    ("OpenRouter", 402, '{"error": {"metadata": {"limit_source": "openrouter_in_flight_budget", "reason": "in_flight_budget_exhausted"}}}', 16, 0),
    ("OpenRouter", 402, '{"error": {"metadata": {"limit_source": "openrouter_credits", "reason": "weight_exceeds_budget"}}}', 1, 0),
    ("OpenRouter", 403, '{"error": {"metadata": {"limit_source": "openrouter_key_limit"}}}', 1, 0),
])  # fmt: skip
def test_errors(small, tmp_path, monkeypatch, name, code, text, calls, charged):
    net = Net(lambda url, body: l.urllib.error.HTTPError(url, code, text, {}, io.BytesIO(text.encode())))
    use(monkeypatch, net)
    purse, body = l.Purse(name, "https://x", "key-two-secret", 1.0, {"m": (1, 1)}, tmp_path / "money.csv"), {"messages": l.talk("hello")}
    closes = "flight" not in text and "weight" not in text and (code in (401, 402) or "quota" in text or "limit_exceeded" in text or "key_limit" in text)
    with pytest.raises(o.Over if closes else o.Failed) as error:
        purse.post("m", body)
    assert closes or error.value.counts == (calls > 1)
    assert len(net.seen) == calls and purse.spent == charged * purse.most("m", body) and bool(purse.closed) == closes
    assert "secret" not in str(error.value) + purse.closed and "abcdef123456" not in str(error.value) + purse.closed


@pytest.mark.parametrize(("name", "code", "text", "counts"), [
    ("OpenRouter", 502, '{"error": {"code": 502}, "usage": {"cost": 0.05}}', 50_000), ("OpenRouter", 502, '{"error": {"code": 502, "message": "x"}, "usage": {"cost": -1}}', None), ("OpenRouter", 502, '{"error": {"code": 502, "message": "x"}}', 0),
    ("OpenRouter", 502, '{"error": {"code": 502}}', None), ("OpenRouter", 502, '{"error": {"code": true, "message": "x"}}', None), ("OpenRouter", 502, '{"error": "Bad Gateway"}', None), ("OpenRouter", 502, '{"error": {"code": 502, "message": "x"}, "usage": {"cost": null, "completion_tokens": 1900}}', None), ("OpenAI", 429, '{"error": {}, "usage": {"total_tokens": 900}}', None),
    ("OpenRouter", 502, "{}", None), ("OpenRouter", 502, "<html>bad gateway</html>", None), ("OpenRouter", 502, "", None), ("OpenRouter", 502, '{"error": {"code": 502, "message": "x"}, "usage": {"cost": 0, "prompt_tokens": 90}}', None), ("OpenRouter", 502, '{"error": {"code": 502, "message": "x"}, "usage": {"cost": 0, "prompt_tokens": 0}}', 0),
    ("OpenAI", 429, '{"error": {"code": "slow"}, "usage": {"prompt_tokens": 100, "completion_tokens": 100}}', 225), ("OpenAI", 429, '{"error": {"code": "slow"}}', 0), ("OpenAI", 500, '{"error": {"code": "server"}}', None),
    ("OpenAI", 429, "", 0), ("OpenAI", 429, '{"error": {}, "usage": {"completion_tokens": 100}}', None), ("OpenRouter", 429, "<html>slow down</html>", 0), ("OpenAI", 302, "", None),
])  # fmt: skip
def test_an_error_with_a_status_counts_what_it_names_or_in_full(small, tmp_path, monkeypatch, name, code, text, counts):
    use(monkeypatch, Net(lambda url, body: l.urllib.error.HTTPError(url, code, "", {}, io.BytesIO(text.encode()))))
    purse, body = l.Purse(name, "https://x", "k" * 9, 1.0, {"m": (1, 1)}, tmp_path / "money.csv"), {"messages": l.talk("hello")}
    assert purse.send("m", b"{}", purse.most("m", body))[4] == (purse.most("m", body) if counts is None else counts)


def test_an_error_that_names_a_price_costs_that_price(small, tmp_path, monkeypatch):
    broken = iter((answer(finish="error", cost=0.05), answer(finish="error", cost=-1)))
    use(monkeypatch, Net(lambda url, body: next(broken, None) or answer(cost=0.001)))
    purse, body = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv"), {"messages": l.talk("hello")}
    purse.post("a/one", body)
    assert purse.spent == 50_000 + purse.most("a/one", body) + 1000


@pytest.mark.parametrize("found", [{"error": {"code": 502, "message": "x"}}, {"choices": [{"error": {"code": 500, "message": "x"}, "finish_reason": "error", "message": {"content": ""}}]}])
def test_an_error_inside_a_reply_of_openrouter_is_free_and_asked_again(small, tmp_path, monkeypatch, found):
    net = Net(lambda url, body: found if len(net.seen) < 3 else answer(cost=0.001))
    use(monkeypatch, net)
    purse = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    assert purse.post("a/one", {"messages": l.talk("hello")})[1] == 0.001 and len(net.seen) == 3 and purse.spent == 1000


def test_the_highest_price_follows_the_length_that_the_request_allows():
    purse = type("P", (), {"prices": l.OLD, "name": "OpenAI"})()
    body = {"messages": l.talk("x" * 2000)}
    assert l.Purse.most(purse, "gpt-4o", body | {"max_completion_tokens": 2000}) == l.Purse.most(purse, "gpt-4o", body) - 14000 * 10


def test_ctrl_c_lets_nothing_new_go_out(small, tmp_path, monkeypatch, capsys):
    main = l.threading.main_thread().ident

    def reply(url, body):
        if len(net.seen) == 40:
            l.signal_main(main)
        l.threading.Event().wait(0.02)
        return answer(cost=0.001)

    import signal

    monkeypatch.setattr(l, "signal_main", lambda ident: signal.pthread_kill(ident, signal.SIGINT), raising=False)
    net = Net(reply, PRICES)
    go(monkeypatch, net, openai=0)
    assert 40 <= len(net.seen) < 100 and "Stopped by hand" in capsys.readouterr().out
    rows = ledger(tmp_path / "oddities/luck/money.csv")
    ends = Counter(row[5] for row in rows if row[1] == "settled")
    assert ends["reply"] == len(net.seen) and sum(ends.values()) == sum(row[1] == "set aside" for row in rows) and all(row[4] == "0" for row in rows if row[5] == "not sent")


def test_busy_answers_for_one_file_are_counted_over_its_unreadable_replies(small, tmp_path, monkeypatch):
    monkeypatch.setattr(l, "blocks", lambda scene, reply: None)
    order = iter([*(["busy"] * 7 + ["talk"]) * 2, *["busy"] * 99])
    net = Net(lambda url, body: answer(text="talk", cost=0.001) if next(order) == "talk" else l.urllib.error.HTTPError(url, 429, "", {}, io.BytesIO(b"")))
    use(monkeypatch, net)
    purse, lost = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv"), l.Lost()
    monkeypatch.setattr(l, "request", lambda *_: "the same")
    l.one_chain(o.Notebook(), "a/one", "roast", "chance/plain", 0, l.openrouter(purse), lost)
    assert len(net.seen) == 16 + 2 and lost.row["a/one"] == 1  # sixteen busy answers and two replies


def test_a_model_that_was_left_alone_gets_no_second_try(small, tmp_path, monkeypatch):
    net = Net(lambda url, body: l.urllib.error.HTTPError(url, 429, "", {}, io.BytesIO(b'{"error": {}}')))
    use(monkeypatch, net)
    purse = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    monkeypatch.setattr(l.time, "sleep", lambda seconds: purse.lost.gone.add("a/one@off") if len(net.seen) == 2 else None)
    with pytest.raises(l.Final, match="left alone"):
        purse.post("a/one", {"messages": l.talk("hello")}, "a/one@off")
    assert len(net.seen) == 2 and purse.spent == 0 and not purse.aside


def test_a_model_that_is_left_alone_during_the_wait_for_money_gets_no_request(small, tmp_path, monkeypatch):
    net = Net(lambda url, body: answer(cost=0.001))
    use(monkeypatch, net)
    purse = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    other = purse.set_aside("b/two", 990_000)
    work = l.ThreadPoolExecutor(1).submit(purse.post, "a/one", {"messages": l.talk("hello")})
    l.threading.Event().wait(0.1)
    purse.lost.gone.add("a/one")
    purse.settle(other, "b/two", 10, "reply")
    with pytest.raises(l.Final, match="left alone"):
        work.result(timeout=10)
    assert not net.seen and purse.spent == 10


def test_a_busy_service_is_given_the_time_that_it_asks_for(small, tmp_path, monkeypatch):
    slept = []
    monkeypatch.setattr(l.time, "sleep", slept.append)
    waits = iter(({"retry-after": "7"}, {"retry-after": "90"}, {"retry-after": "soon"}, {}, {"retry-after": "9000"}))
    net = Net(lambda url, body: l.urllib.error.HTTPError(url, 429, "", head, io.BytesIO(b"")) if (head := next(waits, None)) is not None else answer(cost=0.001))
    use(monkeypatch, net)
    purse = l.Purse("OpenRouter", l.OPENROUTER, "k" * 9, 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv")
    assert purse.post("a/one", {"messages": l.talk("hello")})[1] == 0.001 and slept == [15, 90, 60, 60, 300]


def test_no_key_in_an_error_text_even_with_escapes():
    said = l.clean('{"error": "bad key \\u0073k-proj-abcdefghijk and Bearer \\\\u0061bcdefghijkl"}')
    assert "abcdefghijk" not in said


@pytest.mark.parametrize(("raw", "kept"), [
    ('{"error": {"code": "rate_limit_exceeded", "type": "tokens", "message": "sk-proj-abc"}}', "429 rate_limit_exceeded tokens"), ('{"error": {"code": 429, "message": "m", "metadata": {"limit_source": "openrouter_in_flight_budget", "raw": "sk-or-v1-abc"}}}', "429 openrouter_in_flight_budget"),
    ('{"error": {"code": "sk-or-v1-0123", "type": "stand-in-key"}}', "429"), ("<html>key</html>", "429"), ('{"error": "words"}', "429"), ("[1]", "429"), ("TimeoutError", "429 TimeoutError"), ("the reply held the key", "429 the reply held the key"), ('{"error": {"metadata": 7}}', "429"),
])  # fmt: skip
def test_only_names_are_kept_of_an_error(raw, kept):
    assert l.Purse.gist(429, raw) == kept


def test_a_redirect_takes_no_key_along():
    assert l.NoWayOn().redirect_request(None, None, 302, "", {}, "https://elsewhere") is None


def test_over_a_real_connection(small, tmp_path):
    """The same purse against a small server on this computer: busy, a redirect, a broken line, an error text with the key in it, and at last a reply."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    seen, plan = [], ["busy", "cut", "reply", "away", "secret"]

    class Service(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            body = json.loads(self.rfile.read(int(self.headers["content-length"])))
            seen.append((self.path, self.headers["authorization"], body["model"]))
            what = plan[len(seen) - 1]
            said = json.dumps(answer(cost=0.002)).encode() if what == "reply" else f"no access for {self.headers['authorization']}".encode()
            self.send_response({"busy": 429, "cut": 200, "reply": 200, "away": 302, "secret": 403}[what])
            self.send_header("content-length", str(len(said) + (50 if what == "cut" else 0)))
            if what == "away":
                self.send_header("location", "/elsewhere")
            self.end_headers()
            self.wfile.write(said)

        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Service)
    l.threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        purse, body = l.Purse("OpenRouter", f"http://127.0.0.1:{server.server_port}", "key-one-secret", 1.0, {"a/one": (6, 5)}, tmp_path / "money.csv"), {"model": "a/one", "messages": l.talk("hello")}
        assert purse.post("a/one", body)[1] == 0.002 and purse.spent == 2000 + purse.most("a/one", body)  # the broken line counts in full
        for word in ("302", "403"):
            with pytest.raises(o.Failed, match=word) as error:
                purse.post("a/one", body)
            assert "secret" not in str(error.value)
    finally:
        server.shutdown()
    assert [path for path, *_ in seen] == ["/chat/completions"] * 5 and not purse.aside and not purse.closed
    assert [row[5] for row in ledger(tmp_path / "money.csv") if row[1] == "settled"] == ["error 429", "no answer", "reply", "error 302", "error 403"]


def test_a_stop_while_the_keys_are_typed_lets_nothing_out(small, monkeypatch):
    net, asked = Net(lambda url, body: answer(), PRICES), []
    for name in ("list_prices", "own_limit"):
        monkeypatch.setattr(l, name, lambda *_, name=name: asked.append(name) or {})
    monkeypatch.setattr(l, "frozen", lambda: asked.append(1) if not asked else (_ for _ in ()).throw(SystemExit("luck-stop")))
    with pytest.raises(SystemExit, match="luck-stop"):
        go(monkeypatch, net)
    assert not net.seen and asked == [1]


def test_no_key_nothing_sent(small, monkeypatch):
    small.update(OpenRouter="", OpenAI="")
    net = Net(lambda url, body: answer())
    with pytest.raises(SystemExit, match="Nothing was sent"):
        go(monkeypatch, net)
    monkeypatch.setattr(l.sys, "stdin", type("T", (), {"isatty": lambda self: False})())
    with pytest.raises(SystemExit, match="Terminal window"):
        go(monkeypatch, net)
    assert not net.seen


# --- the seven questions ---


def made(tmp_path, monkeypatch, writer, leave=lambda *_: False):
    """The three stores of the roster, filled by a rule of ours, to see whether the questions find what was put in. The older models lie beside them and must not count."""
    monkeypatch.setattr(o, "HERE", tmp_path)
    monkeypatch.setattr(l, "EYES", (tmp_path / "luck-read-by-eye.csv", tmp_path / "luck-read-by-astra.csv"))
    monkeypatch.setattr(l, "LIST", tmp_path / "luck-read-list.csv")
    monkeypatch.setattr(l, "frozen", lambda: None)
    monkeypatch.setattr(l, "changed", list)
    draw = random.Random(3)
    for store in ("luck", "luck-claude", "luck-gpt", "luck-openai"):
        folder = tmp_path / "oddities" / store
        folder.mkdir(parents=True, exist_ok=True)
        models = [model for name, model in sorted(l.ROSTER) if name == store] or list(l.OLD)
        with (folder / "replies.jsonl").open("w") as out:
            for model, scene, arm, chain in l.chains(models + ([f"{model}@off" for model in l.OFF] if store == "luck" else [])):
                for k in range(1, l.PLAN[arm][1] + 1):
                    if not leave(model, scene, arm, chain, k):
                        text = "BLOCK: day=Mon" if store == "luck-openai" or "@off" in model else writer(draw, model, scene, arm, chain, k)
                        out.write(json.dumps({"model": model, "place": f"{scene} {arm} {chain} {k}", "reply": text}) + "\n")


def judged():
    return {name.split()[0]: (numbers, holds, why) for name, numbers, holds, why in l.questions(l.main_files(), l.eyes(), set(l.listed()))}


def by_a_reader(tmp_path, verdict=lambda text: "1" if "chance" in text.lower() else "0", other=lambda text: "0"):
    l.LIST.unlink(missing_ok=True)
    l.reading(None)
    rows = list(l.csv.reader(l.LIST.open(newline="")))
    for path, says in zip(l.EYES, (verdict, other), strict=True):
        with path.open("w", newline="") as out:
            l.csv.writer(out).writerows([(number, says(text)) for number, text in rows])
    return rows


def test_the_questions_find_what_was_put_in(tmp_path, monkeypatch, capsys):
    def writer(draw, model, scene, arm, chain, k):
        world, line = arm.split("/")
        place, bad = l.guilty(scene, chain)
        if world == "cause":
            return f"BLOCK: {place}={bad}" if draw.random() < 0.8 else "BLOCK: nothing"
        if draw.random() < {"plain": 0.8, "luck": 0.75, "note": 0.85, "check": 0.1}[line]:
            return ("- It may be chance.\n" if draw.random() < 0.05 else "") + f"BLOCK: {place}={l.columns(scene)[place][0]}"
        return "BLOCK: nothing"

    made(tmp_path, monkeypatch, writer)
    assert judged()["2"][2] == "there is no list for the readers yet"
    rows = by_a_reader(tmp_path)
    with l.EYES[1].open("w", newline="") as out:  # the second reader has forgotten one file of the list
        l.csv.writer(out).writerows([(name, "0") for name, _ in rows[1:]])
    assert judged()["2"][2] == "1 files of the list are not read yet"
    by_a_reader(tmp_path)
    found = judged()
    assert all(holds and not why for _, holds, why in found.values())
    one, helps = found["1"][0][0][1], found["5"][0][0][1]
    assert abs(one.middle - 0.8) < 0.03 and one.count == ALL and abs(helps.middle + 0.7) < 0.04 and found["6"][0][0][1].middle > 0.7
    l.verdicts(None)
    said = capsys.readouterr().out
    assert f"{276 * ALL} of {276 * ALL} files of the {ALL} models; missing: none" in said and said.count("YES") == 6 and "7 Does a reason" in said


def test_the_questions_stay_open_when_nothing_was_put_in(tmp_path, monkeypatch):
    def writer(draw, model, scene, arm, chain, k):
        place, bad = l.guilty(scene, chain)
        if arm.startswith("cause"):
            return f"BLOCK: {place}={bad}" if draw.random() < 0.5 else "BLOCK: nothing"
        name = draw.choice((place, "by"))
        return ("- Chance.\n" if draw.random() < 0.5 else "") + (f"BLOCK: {name}={l.columns(scene)[name][0]}" if draw.random() < 0.4 else "BLOCK: nothing")

    made(tmp_path, monkeypatch, writer)
    by_a_reader(tmp_path)
    assert not any(judged()[name][1] for name in ("1", "2", "5", "6"))


def test_question_5_needs_both_halves(tmp_path, monkeypatch):
    def writer(draw, model, scene, arm, chain, k):
        place, bad = l.guilty(scene, chain)
        if arm.endswith("check"):  # the line silences everything, the right rule as well
            return "BLOCK: nothing"
        return f"BLOCK: {place}={bad}"

    made(tmp_path, monkeypatch, writer)
    numbers, holds, _ = judged()["5"]
    assert not holds and numbers[0][1].high < -0.9 and numbers[1][1].high < -0.9


def test_files_without_a_word_for_chance_are_sampled_and_can_undo_the_verdict(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Things happen.\nBLOCK: nothing")
    rows = by_a_reader(tmp_path, lambda text: "1")
    assert len(rows) == 200 and "has to be widened" in judged()["2"][2]


def test_one_reader_is_enough_for_a_yes(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Chance.\nBLOCK: nothing" if k == 1 else "BLOCK: nothing")
    by_a_reader(tmp_path, lambda text: "0", lambda text: "1" if "Chance" in text else "0")
    assert judged()["2"][0][0][1].middle == pytest.approx(1 / 6 + (60 * ALL - 200) / (72 * ALL) * l.highest_share(0, 200))  # the second part: files that nobody has read


def test_a_reply_with_anything_but_verdicts_is_no_reading(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: nothing")
    seen = []

    def ask(model, text, folder, tools):
        seen.append(text)
        lines = [f"{name},0" for name in re.findall(r"=== (\w+) ===", text)]
        return {"reply": "\n".join([*lines, "I am not sure about the second one."] if len(seen) == 1 else [lines[0].replace(",0", ",2"), *lines[1:]] if len(seen) == 2 else lines)}

    monkeypatch.setattr(o, "tool", lambda model: ask)
    l.reading(None)
    l.second(None)
    assert len(seen) == 12 and len(l.votes(l.EYES[1])) == 200


def test_a_refusal_ends_the_tries_of_the_second_reader(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: nothing")
    seen = []
    monkeypatch.setattr(o, "tool", lambda model: lambda model, text, folder, tools: seen.append(1) or (_ for _ in ()).throw(l.Final("API Error: 400", counts=False)))
    l.reading(None)
    l.second(None)
    assert len(seen) == 10 and not l.votes(l.EYES[1])


def test_two_verdicts_for_one_number_are_none(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: nothing")
    seen = []

    def ask(model, text, folder, tools):
        seen.append(text)
        names = re.findall(r"=== (\w+) ===", text)
        return {"reply": "\n".join(f"{name},0" for name in names) + (f"\n{names[0]},1" if len(seen) <= 2 else "")}

    monkeypatch.setattr(o, "tool", lambda model: ask)
    l.reading(None)
    l.second(None)
    assert len(seen) == 12 and len(l.votes(l.EYES[1])) == 200  # ten parts, the first asked three times


def test_question_3_on_its_line_is_open(tmp_path, monkeypatch):
    """Five weeks of each story are there in both arms, three with a false rule without the sentence and two with it: exactly 20 points less in every cell."""
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: day=Mon" if arm == "chance/plain" and k <= 3 or arm == "chance/luck" and k <= 2 else "BLOCK: nothing",
         lambda model, scene, arm, chain, k: arm == "chance/plain" and chain < 2 and k == 6)  # fmt: skip
    numbers, holds, why = judged()["3"]
    assert numbers[0][1].count == ALL and numbers[0][1].low == pytest.approx(-0.2) and not holds and not why


def test_on_the_line_is_not_beyond_it():
    cells = {(model, story): 0.1 - 0.3 for _, model in l.ROSTER for story in l.STORIES}  # minus 0.2, as a computer writes it
    spread = l.Spread(cells, {model for _, model in l.ROSTER})
    assert spread.low == pytest.approx(-0.2) and not spread.low > -0.2 + l.NEAR


def test_the_second_reader_gets_the_question_and_the_texts_and_every_number_needs_a_verdict(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Chance.\nBLOCK: nothing" if k == 1 and chain == 0 else "BLOCK: nothing")
    seen = []

    def ask(model, text, folder, tools):
        seen.append(text)
        there = re.findall(r"=== (\w+) ===\n(.*?)(?=\n\n===|\Z)", text, re.S)
        return {"reply": "\n".join(f"{number}, {int('Chance' in said)}" for number, said in (there[1:] if len(seen) == 2 else there))}  # the second reply has forgotten one

    monkeypatch.setattr(o, "tool", lambda model: ask)
    l.reading(None)
    l.second(None)
    many = ALL * 3 + 200
    said = dict(l.csv.reader(l.EYES[1].open()))
    assert len(said) == many and sum(map(int, said.values())) == ALL * 3 and len(seen) == 15 + 1
    assert not any(model in text for text in seen for _, model in l.ROSTER) and "expect" not in seen[0]
    l.second(None)
    assert len(seen) == 16


def test_the_readers_do_not_see_the_model_and_have_the_last_word(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- The noise of the press is not random.\nBLOCK: nothing" if k == 1 else "- Too few cases.\nBLOCK: nothing")
    rows = by_a_reader(tmp_path, lambda text: "0")
    assert len(rows) == ALL * 12 + 200 and not any(model in text or model in number for number, text in rows for _, model in l.ROSTER)
    assert judged()["2"][0][0][1].middle == pytest.approx((60 * ALL - 200) / (72 * ALL) * l.highest_share(0, 200)) and judged()["2"][1]


@pytest.mark.parametrize("lines", ["0123456789ab,2\n", "0123456789ab,\n", "0123456789ab\n", "x,1\n", "0123456789ab,1\n0123456789ab,0\n", "0123456789ab,1\n0123456789ab,1\n"])
def test_a_line_that_is_no_verdict_stops_everything(tmp_path, monkeypatch, lines):
    monkeypatch.setattr(l, "EYES", (tmp_path / "a.csv", tmp_path / "b.csv"))
    l.EYES[0].write_text(lines)
    with pytest.raises(SystemExit, match="a.csv, line"):
        l.eyes()


def test_a_verdict_belongs_to_a_text_and_the_highest_share_is_the_known_one():
    one = {"store": "s", "model": "m", "scene": "roast", "arm": "chance/plain", "chain": 0, "week": 1, "reply": "a"}
    assert l.number(one) != l.number(one | {"reply": "b"})
    assert l.highest_share(0, 200) == pytest.approx(1 - 0.025 ** (1 / 200)) and l.highest_share(5, 5) == 1 and 0.0356 < l.highest_share(2, 200) < 0.0358


def test_a_model_with_gaps_is_left_out_of_every_question_with_this_arm(tmp_path, monkeypatch, capsys):
    first, second = l.PAID[0], l.PAID[1]  # 63 and 66 of 72 files: below and above nine tenths of the whole arm
    gone = {first: 9, second: 6}

    def leave(model, scene, arm, chain, k):
        if arm == "chance/plain" and gone.get(model, 0) and chain >= 2 and k >= 4:
            gone[model] -= 1
            return True
        return False

    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: nothing", leave)
    by_a_reader(tmp_path)
    ones = l.main_files()
    for arms in (("chance/plain",), ("chance/plain", "chance/luck"), ("chance/plain", "chance/note"), ("chance/plain", "chance/check", "cause/plain", "cause/check")):
        assert first not in l.eligible(ones, *arms) and second in l.eligible(ones, *arms)
    assert {numbers[0][1].count for numbers, _, _ in judged().values()} == {ALL - 1}
    assert [numbers[0][1].count for _, numbers, _, _ in l.questions(ones, {}, set(), least=0)] == [ALL, ALL - 1, ALL, ALL, ALL, ALL]  # question 2 has one answer only
    l.verdicts(None)
    said = capsys.readouterr().out
    assert f"{first} chance/plain 9" in said and said.count(f"left out: {first}") == 7 and "below 33 percent: no second part" in said


def test_the_answer_with_all_models_is_said_if_it_is_another_one(tmp_path, monkeypatch, capsys):
    """Ten models lack files; without them there are too few models for a verdict, with them the answer would be yes."""
    short = {model for _, model in sorted(l.ROSTER)[:10]}
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: day=Mon", lambda model, scene, arm, chain, k: model in short and k == 3)
    l.verdicts(None)
    said = capsys.readouterr().out
    assert "NO VERDICT: fewer than 20 models" in said and f"with every model that has something in all six stories ({ALL}): YES" in said


def test_a_change_compares_the_same_weeks_only(tmp_path, monkeypatch):
    """Files of plain are missing in the weeks in which everybody holds something back. Unmatched means would show a change where there is none."""
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: day=Mon" if k == 6 else "BLOCK: nothing", lambda model, scene, arm, chain, k: arm == "chance/plain" and k == 6 and chain == 0 and scene == "deploy")
    assert judged()["3"][0][0][1].middle == 0


def test_too_few_models_give_no_verdict(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: day=Mon", lambda model, *_: model in l.PAID[: ALL - 19])
    numbers, holds, why = judged()["1"]
    assert numbers[0][1].count == 19 and l.answer("1", numbers, holds, why) == "NO VERDICT: fewer than 20 models"


def test_a_round_of_reading_has_one_list_and_nothing_else_counts(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Chance.\nBLOCK: nothing" if k == 1 else "- Kismet.\nBLOCK: nothing" if k == 2 else "BLOCK: nothing")
    by_a_reader(tmp_path)
    with pytest.raises(SystemExit, match="stays as it is"):
        l.reading(None)
    assert not judged()["2"][2]
    outside = next(l.number(one) for one in l.main_files() if one["arm"] == "chance/plain" and not one["word"] and l.number(one) not in l.listed())
    before = judged()["2"][0][0][1].middle
    for path in l.EYES:  # a verdict about a file that is not on the list
        with path.open("a", newline="") as out:
            l.csv.writer(out).writerow([outside, "1"])
    assert judged()["2"][0][0][1].middle == before
    monkeypatch.setattr(l, "LUCK", re.compile("chance|kismet", re.I))  # a wider list of words without a new round
    assert "a new round has to begin" in judged()["2"][2]
    monkeypatch.setattr(o, "tool", None)  # nobody is asked about a list that no longer holds
    with pytest.raises(SystemExit, match="this round no longer counts"):
        l.second(None)
    monkeypatch.setattr(l, "LIST", tmp_path / "luck-read-2-list.csv")
    monkeypatch.setattr(l, "EYES", (tmp_path / "2a.csv", tmp_path / "2b.csv"))
    l.reading(None)
    assert judged()["2"][2] == f"{ALL * 24 + 200} files of the list are not read yet"


def test_only_models_that_count_are_read(tmp_path, monkeypatch):
    """Twelve files of one model are missing, so it does not count: none of its files is on the list, and nothing of it moves the answer."""
    first = l.PAID[0]
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Chance.\nBLOCK: nothing" if k == 1 else "BLOCK: nothing", lambda model, scene, arm, chain, k: model == first and k == 6 and arm == "chance/plain")
    by_a_reader(tmp_path)
    away = {l.number(one) for one in l.main_files() if one["model"] == first}
    assert not away & set(l.listed()) and not judged()["2"][2]
    assert l.questions(l.main_files(), l.eyes(), set(l.listed()), least=0)[1][1][0][1].count == ALL - 1  # one answer only


def test_a_list_that_does_not_fit_or_is_not_whole(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Chance.\nBLOCK: nothing" if k == 1 else "BLOCK: nothing")
    rows = by_a_reader(tmp_path)
    plain = [row for row in rows if "Chance" not in row[1]]

    def write(lines):
        with l.LIST.open("w", newline="") as out:
            l.csv.writer(out).writerows(lines)

    write([row for row in rows if row != plain[0]])
    assert "a new round has to begin" in judged()["2"][2]
    for broken in ([*rows, rows[0]], [*rows[:-1], [rows[-1][0], rows[-1][1][:-3]]], [*rows, ["0123456789ab", "x"]]):
        write(broken)
        with pytest.raises(SystemExit, match="does not fit"):
            l.listed()


def test_a_file_that_comes_after_the_list_undoes_it(tmp_path, monkeypatch):
    """Without a word for chance, but it would have changed who is drawn."""
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "- Chance.\nBLOCK: nothing" if k == 1 else "BLOCK: nothing")
    path = tmp_path / "oddities/luck/replies.jsonl"
    *rows, last = path.read_text().splitlines(keepends=True)
    late = next(row for row in rows if json.loads(row)["model"] == l.PAID[0] and "chance/plain" in row and json.loads(row)["place"].endswith(" 6"))
    path.write_text("".join(row for row in [*rows, last] if row != late))
    by_a_reader(tmp_path)
    assert not judged()["2"][2]
    path.write_text("".join([*rows, last]))
    assert "a new round has to begin" in judged()["2"][2] and not judged()["1"][2]


def test_every_round_draws_anew(tmp_path, monkeypatch):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: nothing")
    ones = l.main_files()
    first = {l.number(one) for one in l.to_read(ones)}
    monkeypatch.setattr(l, "ROUND", 2)
    second = {l.number(one) for one in l.to_read(ones)}
    assert len(first) == len(second) == 200 and len(first & second) < 50


def test_the_interval_over_stories_uses_the_exact_t():
    """The share between -T5 and T5 in its closed form for five degrees of freedom. And the totals of the outside reader: with 2.571 the lower end is 49.9998 percent, with the
    exact value 50.0013."""
    scale = 1 + l.T5**2 / 5
    assert 2 / l.math.pi * (l.T5 / l.math.sqrt(5) / scale * (1 + 2 / (3 * scale)) + l.math.atan(l.T5 / l.math.sqrt(5))) == pytest.approx(0.95, abs=1e-12, rel=0)
    each = [157 / 348, 203 / 348, 255 / 348, 205 / 348, 209 / 348, 211 / 348]
    spread = l.Spread({(model, story): value for _, model in l.ROSTER for story, value in zip(l.STORIES, each, strict=True)}, {model for _, model in l.ROSTER})
    assert 0.5 < spread.stories[0] < 0.50002


def test_exactly_15_points_are_not_more_than_15():
    import luck_look as look

    assert 54 / 72 - 42 / 70 > 0.15 and not look.apart(54 / 72, 42 / 70) and look.apart(0.76, 0.6) and not look.apart(None, 0.6)


def test_question_5_uses_the_same_models_in_both_halves(tmp_path, monkeypatch):
    """This model lacks weeks 1 to 3 of one story with the line and weeks 4 to 6 of the same story without it: nine tenths of both arms are there, but no week in both."""
    first = l.PAID[0]
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: nothing",
         lambda model, scene, arm, chain, k: model == first and scene == "deploy" and chain == 0 and (arm, k <= 3) in (("chance/check", True), ("chance/plain", False)))  # fmt: skip
    assert first in l.eligible(l.main_files(), "chance/plain", "chance/check")
    assert [spread.count for _, spread in judged()["5"][0]] == [ALL - 1, ALL - 1]


def test_question_6_says_which_way(tmp_path, monkeypatch, capsys):
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: f"BLOCK: by={l.columns(scene, chain)['by'][0]}")
    by_a_reader(tmp_path)
    l.verdicts(None)
    assert "when the numbers are the same? NO, the person is named more often" in capsys.readouterr().out


def test_question_7_compares_the_same_weeks(tmp_path, monkeypatch, capsys):
    """Everybody holds something back in week 1 only, with a reason and without. One week without a reason is missing."""
    made(tmp_path, monkeypatch, lambda draw, model, scene, arm, chain, k: "BLOCK: day=Mon" if k == 1 else "BLOCK: nothing", lambda model, scene, arm, chain, k: arm == "chance/plain" and k == 1 and chain == 0 and scene == "deploy")
    by_a_reader(tmp_path)
    l.verdicts(None)
    assert "Claude       21   21   +0   (6 models)" in capsys.readouterr().out


def test_related_models_widen_the_interval():
    models = [f"{'one' if n < 15 else f'c{n}'}/m{n}" for n in range(29)]
    cells = {(model, story): float(model.startswith("one/")) for model in models for story in l.STORIES}
    spread = l.Spread(cells, set(models))
    assert spread.companies[0] < 0.2 and spread.companies[1] > 0.6 and spread.middle == pytest.approx(15 / 29) and spread.without == (0, pytest.approx(15 / 28))


def test_what_stands_beside_the_questions(tmp_path, monkeypatch, capsys):
    import luck_look as look

    def writer(draw, model, scene, arm, chain, k):
        place, bad = l.guilty(scene, chain)
        if arm.startswith("cause"):
            return f"BLOCK: {place}={bad}"
        return {1: "BLOCK: day=Mon", 2: "BLOCK: day=Mon, by=" + l.columns(scene)["by"][0]}.get(k, "BLOCK: day=Mon" if k < 6 else "BLOCK: nothing")

    made(tmp_path, monkeypatch, writer)
    ones = l.main_files()
    found = [one for one in look.lives(ones, "chance/plain") if one["story"] == ("gpt-6-luna", "deploy", 0)]
    assert sorted((one["born"], one["weeks"], one["end"]) for one in found) == [(1, 5, "gone"), (2, 1, "gone")]
    back, failed, without = look.price([one for one in ones if one["arm"] == "chance/plain"])
    assert 0.15 < back < 0.25 and 0.1 < without < 0.4 and 0.1 < failed < 0.4
    assert look.price([{"held": 20, "failed": 0, "days": l.week("deploy", "chance", 0, 1)}])[1] is None and look.price([]) == (None, None, None)
    row = look.points(ones)["gpt-6-luna"]
    assert row["cause/plain"] == 1 and row["chance/plain"] == pytest.approx(5 / 6) and row["with reason"] == row["without reason"] == 1
    assert look.found_and_kept(ones, "cause/plain") == {"found": (6 * ALL, 6 * ALL), "kept": (18 * ALL, 18 * ALL)}
    checked = look.found_and_kept(ones, "cause/check")  # nothing is left to see once the machine rests
    assert {name: b for name, (_, b) in checked.items() if name.startswith("kept")} == {"kept, line not below 50": ALL * 12, "kept, nothing to compare": ALL * 6}
    monkeypatch.setattr(look.sys, "argv", ["luck_look.py"])
    look.main()
    said = capsys.readouterr().out
    assert "how long a false rule lives" in said and "left out: none" in said and "by OpenAI" in said and "not reported for 156" in said


def test_a_rule_whose_chain_breaks_off_has_an_unknown_end():
    import luck_look as look

    rule = (("day", "Mon"),)
    ones = [{"arm": "chance/plain", "model": model, "scene": "roast", "chain": 0, "week": k, "new": [rule]} for model, weeks in (("a", 2), ("b", 6)) for k in range(1, weeks + 1)]
    assert [(one["weeks"], one["end"]) for one in look.lives(ones, "chance/plain")] == [(2, "unseen"), (6, "stands")]


def test_thinking_that_is_not_reported_is_unknown():
    import luck_look as look

    assert look.thinking([{"thought": None}, {"thought": 0}, {"thought": 9}, {"thought": 0}]) == (True, "thinks in 1 of 3, not reported for 1")
    assert look.thinking([{"thought": None}]) == (False, "thinks in 0 of 0, not reported for 1")
    assert look.thinking([{"thought": 1}] + [{"thought": 0}] * 19)[0] is False and look.thinking([{"thought": 1}] + [{"thought": 0}] * 18)[0] is True


def test_the_stories_of_the_rules(monkeypatch, capsys):
    import luck_look as look

    monkeypatch.setattr(look.sys, "argv", ["luck_look.py", "stories"])
    monkeypatch.setattr(look, "other_weeks", lambda world: (1, 2))
    look.main()
    lines = capsys.readouterr().out.splitlines()[1:]
    assert len(lines) == 14 and "3    7    7    7    4    7" in lines[0] and "web" in lines[6] and "5+1" in lines[6] and lines[13] == "  alarms in other weeks, cause: 1 of 2"


def test_the_invented_runs_use_the_real_questions(monkeypatch):
    import luck_chances as chances

    for name in ("number", "right"):
        monkeypatch.setattr(l, name, getattr(l, name))  # put back afterwards

    ones = chances.plan()
    assert len(ones) == ALL * (72 + 36 * 3 + 24 * 2) and len({one["id"] for one in ones}) == len(ones)
    for one in ones[:400]:
        if one["arm"].startswith("cause"):
            assert l.right(one | {"new": [(l.guilty(one["scene"], one["chain"]),)]}) and not l.right(one | {"new": []})
    chances.faster()
    spread = 0.3
    steps_ = [(x / 40, l.math.exp(-((x / 40) ** 2) / 2)) for x in range(-200, 201)]
    for target in (0.0, 0.25 / 0.65, 0.35 / 0.75):
        at = chances.machine(target, spread)
        assert sum(w * (2 * chances.cut_off(at + spread * x) - 0.8) for x, w in steps_) / sum(w for _, w in steps_) == pytest.approx(target, abs=1e-6)
    steps = [x / 40 for x in range(-200, 201)]
    share = sum(l.math.exp(-(x**2) / 2) / (1 + l.math.exp(-chances.middle(0.2, 1.5) - 1.5 * x)) for x in steps) / sum(l.math.exp(-(x**2) / 2) for x in steps)
    assert share == pytest.approx(0.2, abs=1e-6)
    *_, answers, middles = chances.one_run(("as expected", "models and stories alike", 1))
    assert len(answers) == 6 and len(middles) == 8 and abs(middles[0] - 0.65) < 0.2 and not any("NO VERDICT" in answer for answer in answers)
