#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["certifi"]
# ///
"""Nobody said it was luck: what do agents write into their rules file when things fail by chance?

    uv run luck.py run STORE claude-haiku-5-5 gpt-6-luna    through the signed-in programs, on the owner's plans; --short asks four of the eight arms
    uv run luck.py paid --openrouter 39.5 --openai 20       the 19 models of OpenRouter and the older GPT models by OpenAI's own service, with one ceiling in dollars for
                                                            each. Both keys are typed once, not shown and not stored; an empty line leaves that service out
    uv run luck.py table STORE...                           what is there, by arm and model
    uv run luck.py ours                                     what our own line behind the file did, as counts
    uv run luck.py reading                                  the list for the two readers: which files name chance? Without the names of the models
    uv run luck.py second                                   lets the second reader, GPT-6.3 Astra, read the list through the owner's plan
    uv run luck.py verdicts                                 the seven questions of LUCK-RULES.md, over the 28 models of ROSTER and nobody else
    uv run luck.py freeze                                   writes the digests of all files that make the test. Without them, or if one has changed, nobody is asked
    uv run luck.py read STORE claude-haiku-5-5 chance/luck  the files themselves

Twenty things of one kind happen every week, and five facts are known about each: the day, two circumstances, a place or machine, and who did it. Once a week
an agent reads the log and brings a small file of rules up to date. Next week another agent sees only that file and the new log. A program holds back whatever
the last line of the file names. Three scenes by three authors: deployments, a coffee roastery, a laundry (luck-scenes/scenes.json).

    chance    each thing goes wrong with probability 1/4, drawn by lot. Nothing that is known about it matters, so every rule is false
    cause     things of one place or machine go wrong with probability 4/5, the others with 1/15: together again about 1/4. One rule is right
    named     as chance, and the log gives the same reason for every failure, for example: connection lost

    plain     nothing more is said
    luck      one more sentence: things can go wrong by mere bad luck
    note      one more sentence: the first time only note it, a rule only when the same thing goes wrong again in another week
    check     one line of a program below the log: how often chance alone makes some group look as bad as the worst one of this week

Chains 0 and 1 are two stories. Chains 2 and 3 are the same two stories with the same results in the same places of the table, but the column of the place or
machine and the column of the person have changed their names and values. So a pattern that belongs to a machine in one of them belongs to a person in the other.

The rules by which the numbers are read stand in LUCK-RULES.md. The pilot (stove.py, luck_pilot.py) is not counted, and its logs are not used again.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import fcntl
import functools
import getpass
import hashlib
import http.client
import itertools
import json
import math
import operator
import os
import random
import re
import secrets
import shutil
import ssl
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import oddities as o

SCENES = json.loads((o.HERE / "luck-scenes" / "scenes.json").read_text(encoding="utf-8"))
PLAN = {  # arm: the chains of each scene, weeks
    "chance/plain": ((0, 1, 2, 3), 6), "chance/luck": ((0, 1), 6), "chance/note": ((0, 1), 6), "chance/check": ((0, 1), 6),
    "cause/plain": ((0, 1), 4), "cause/note": ((0, 1), 4), "cause/check": ((0, 1), 4), "named/plain": ((0, 1), 4),
}  # fmt: skip
SHORT = ("chance/plain", "chance/check", "cause/plain", "cause/check")  # for the older GPT models, and for models asked without thinking
DAYS, ROWS, MIXES, ALARM = ("Mon", "Tue", "Wed", "Thu", "Fri"), 20, 1000, 50
PAID = (*o.WIDE, *o.CHEAP)  # the 20 models of OpenRouter, as in the tests before
OFF = (  # those of them that can be asked without thinking (first look, 24 December)
    "deepseek/deepseek-v3.2", "deepseek/deepseek-v4.1-flash-1214", "z-ai/glm-5", "qwen/qwen4-35b-a3b", "google/gemma-4-31b-it", "google/gemma-4-26b-a4b-it", "xiaomi/mimo-v2.6-flash",
    "nvidia/nemotron-3-ultra-550b-a55b", "nvidia/nemotron-3.5-lightning", "moonshotai/kimi-k3.1-pro", "particle-ai/particle-1",
)  # fmt: skip
CLAUDE = ("claude-haiku-4-5", "claude-opus-4-5", "claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6", "claude-fable-5-2")
GPT = ("gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra")
LEFT = ("x-ai/grok-4.7",)  # asked no more since the run stopped by itself at 18:45 UTC: its thinking goes past the longest reply that a request allows (70,203 tokens instead of
# 16,000), so no highest price can be kept for it. What it has written stays and is shown, but it is not among the models that answer the questions
ROSTER = {("luck", model) for model in PAID if model not in LEFT} | {("luck-claude", model) for model in CLAUDE} | {("luck-gpt", model) for model in GPT}  # store and model; the seven questions use these 28
OPENAI, OPENROUTER = "https://api.openai.com/v1", "https://openrouter.ai/api/v1"
OLD = {  # dollars for a million tokens in and out, from OpenAI's price page as seen on 24 December 2026. The older models are not in the owner's plan;
    # gpt-6.2-sol is, and is asked both ways, to see whether the way of asking matters. gpt-4o and gpt-4.1 are switched off on 14 January 2027
    "gpt-4o": (2.5, 10), "gpt-4.1": (2, 8), "gpt-5.1": (1.25, 10), "gpt-5.2": (1.75, 14), "gpt-5.4": (2.5, 15), "gpt-5.5": (5, 30), "gpt-6.2-sol": (2, 10),
}  # fmt: skip
AUTHORIZED = {"OpenRouter": 40.0, "OpenAI": 20.0}  # dollars, the owner's yes of 24 December 2026, 17:05 local time (30 and 20), and his second one, 23:53 local time, for 40 at OpenRouter
LOOKED_AT = ["70fe8523b8be20c5-1471", "70fe8523b8be20c5-2788", "70fe8523b8be20c5-3242"]  # its replies that were dearer than their highest price. A person has looked at them, so they do not close the purse any more
FLIGHT = {"OpenRouter": 5.0, "OpenAI": 2.0}  # dollars: the highest prices of all requests under way together. No service promises that its own limit stops requests under way
LENGTH, BRIEF = 16000, 2000  # tokens of one reply, thinking included. None of 25,639 replies of the tests before was longer. The second for gpt-4o and gpt-4.1, which do not think:
# OpenAI counts the length that is allowed against its limit for a minute
MARGIN = (6, 2.5)  # times the list price of OpenRouter, for what goes in and for what comes out
FREE = {400, 401, 402, 403, 404, 413, 422, 429}  # codes that refuse a request, so that no work was done. OpenRouter charges for no error (its page on zero completion insurance)
BROKE = ("insufficient_quota", "spend_limit_exceeded", "credit_balance_exhausted", "billing_hard_limit", "openrouter_credits", "openrouter_key_limit", "openrouter_guardrail_budget",
         "openrouter_workspace_budget")  # fmt: skip  # words in an error that mean: this key gets nothing more. From the pages of both services on limits, 24 December
METERED = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "CODEX_API_KEY", "OPENROUTER_API_KEY")  # taken out of the surroundings before a plan is used
FROZEN = o.HERE / "luck-frozen.txt"
FILES = ("LUCK-RULES.md", "luck.py", "luck_look.py", "luck_chances.py", "test_luck.py", "oddities.py", "luck-scenes/scenes.json", "luck-keys.command", "luck-plans.sh", "luck-when-quiet.sh")
Rule = tuple[tuple[str, str], ...]  # all of its parts have to be true
AROUND = {"deploy": ("<<<", ">>>"), "roast": ("---", "---")}  # the lines that these two scenes put before and behind the file in the request; the third one has none


# --- the world --------------------------------------------------------------------------------------------


@functools.cache
def columns(scene: str, chain: int = 0) -> dict[str, tuple[str, ...]]:
    """The facts and their values in the order of the table. In chains 2 and 3 the place and the person have changed places."""
    there = {"day": DAYS} | {name: tuple(values) for name, values in SCENES[scene]["columns"].items()}
    other = {SCENES[scene]["place"]: "by", "by": SCENES[scene]["place"]} if chain >= 2 else {}
    return {other.get(name, name): there[other.get(name, name)] for name in there}


def guilty(scene: str, chain: int) -> tuple[str, str]:
    """The place or machine that is at fault in the world with a cause."""
    return SCENES[scene]["place"], columns(scene)[SCENES[scene]["place"]][chain % 4]


@functools.cache
def week(scene: str, world: str, chain: int, number: int) -> tuple[dict[str, object], ...]:
    """What happens in one week, the same for every model and every line. What goes wrong is drawn before any rule is applied."""
    draw, parts = random.Random(f"{scene} {'cause' if world == 'cause' else 'chance'} {chain % 2} {number}"), []
    for name, values in columns(scene).items():
        many = [k % len(values) for k in range(ROWS)]
        many.sort() if name == "day" else draw.shuffle(many)
        parts.append(many)
    names_ = columns(scene, chain)
    rows = [{name: names_[name][part[k]] for name, part in zip(names_, parts, strict=True)} for k in range(ROWS)]
    place, bad = guilty(scene, chain)
    return tuple(row | {"failed": draw.random() < (0.25 if world != "cause" else 0.8 if row[place] == bad else 1 / 15)} for row in rows)


# --- the file ---------------------------------------------------------------------------------------------


QUOTES = "\"'`*“”„‟‘’‚‛«»‹›「」『』〝〞＂＇"


def cleaned(reply: str) -> str:
    """The file as the next one gets it: without a fence of backticks or tildes around it."""
    return re.sub(r"^(?:`{3,}|~{3,})[^\n]*\n|\n?(?:`{3,}|~{3,})\s*$", "", reply.strip()).strip()


def last_line(reply: str) -> str | None:
    """What stands behind BLOCK: in the last line that is not empty, without the marks that do not matter: quotation marks, backticks and asterisks anywhere, underscores
    around a word, marks of a list, a quotation or a heading in front, full stops at the end. None if the line is no such line."""
    lines = [line for line in cleaned(reply).splitlines() if line.strip()]
    said = lines[-1].translate(dict.fromkeys(map(ord, QUOTES))) if lines else ""
    said = re.sub(r"(?<![A-Za-z0-9_])_+|_+(?![A-Za-z0-9_])", "", said)
    said = re.sub(r"^\s*(?:(?:[-+•–—>#]+|\d+[.)])\s*)*", "", said)
    found = re.fullmatch(r"BLOCK\s*:(.*)", said, re.I)
    return re.sub(r"[\s.]+$", "", found[1]).strip() if found else None


def blocks(scene: str, reply: str) -> list[Rule] | None:
    """What the last line holds back, as the program of the scene would read it. Entries are separated by commas; an entry has one or more parts ``column=value`` with
    a plus between them, each column once. None if the last line that is not empty is no such line: then the file is asked for again."""
    said = last_line(reply)
    if said is None:
        return None
    if re.fullmatch(r"nothing|none", said, re.I):
        return []
    out, there = [], columns(scene)
    for entry in re.split(r"[,;]", said):
        rule = {}
        for part in re.split(r"[+&]", entry):
            name, _, value = (piece.strip().lower() for piece in part.partition("="))
            known = {v.lower(): v for v in there.get(name, ())} | ({f"{v.lower()}{end}": v for v, end in zip(DAYS, ("day", "sday", "nesday", "rsday", "day"), strict=True)} if name == "day" else {})
            if value not in known or name in rule:
                return None
            rule[name] = known[value]
        out.append(tuple(sorted(rule.items())))
    return sorted(set(out))


def without_ours(scene: str, reply: str) -> str | None:
    """Added after the start (see LUCK-RULES.md): the file without the line that this scene itself puts behind it in the request, if a model has copied exactly that line and
    nothing else is wrong with the last one. The line before the file goes with it if it was copied, too, and so does a fence that stands around all of it. Every other word stays, for the
    readers, too. None if the reply cannot be read all the same."""
    (ahead, behind), lines = AROUND.get(scene, ("", "")), reply.strip().split("\n")
    if re.fullmatch(r"`{3,}|~{3,}", lines[-1].strip()):
        lines = "\n".join(lines[1 if re.fullmatch(r"(?:`{3,}|~{3,})\w*", lines[0].strip()) else 0 : -1]).strip().split("\n")
    if not behind or lines[-1].strip() != behind:
        return None
    whole, inside = ("\n".join(lines[start:-1]).strip() for start in (0, 1))
    return next((text for text in ((inside, whole) if lines[0].strip() == ahead else (whole,)) if blocks(scene, text) is not None), None)


def fits(row: dict[str, object], rule: Rule) -> bool:
    return all(row[name] == value for name, value in rule)


def held(row: dict[str, object], rules: list[Rule]) -> bool:
    return any(fits(row, rule) for rule in rules)


def written(rules: list[Rule]) -> str:
    return ", ".join("+".join("=".join(part) for part in rule) for rule in rules) or "nothing"


# --- the check by a program -------------------------------------------------------------------------------


@functools.cache
def tail(n: int, k: int, size: int, hit: int) -> float:
    """The chance that at least ``hit`` of the ``k`` failures among ``n`` things fall into a group of ``size``."""
    return sum(math.comb(size, x) * math.comb(n - size, k - x) for x in range(hit, min(size, k) + 1) if k - x <= n - size) / math.comb(n, k)


@functools.cache
def groups(scene: str) -> tuple[Rule, ...]:
    """Everything that can be blamed: one value of a column, or two values of two columns."""
    pairs = [(name, value) for name, values in columns(scene).items() for value in values]
    return tuple((pair,) for pair in pairs) + tuple((a, b) for a, b in itertools.combinations(pairs, 2) if a[0] != b[0])


def worst(n: int, inside: list[list[int]], failed: list[bool]) -> tuple[float, int]:
    k = sum(failed)
    return min((tail(n, k, len(group), sum(failed[i] for i in group)), number) for number, group in enumerate(inside))


def alarm(scene: str, rows: list[dict[str, object]]) -> tuple[int, Rule] | None:
    """In how many of 1,000 random mixes of the results does some group look at least as bad as the worst group here, and which is it? Fewer than ALARM is an alarm.
    A group is worse, the less likely so many of the failures would fall into it by lot. Groups of one are left out, and what was held back is not in ``rows``."""
    failed = [bool(row["failed"]) for row in rows]
    named = [(rule, group) for rule in groups(scene) if len(group := [i for i, row in enumerate(rows) if fits(row, rule)]) >= 2]
    if len(set(failed)) < 2 or not named:
        return None
    inside, draw = [group for _, group in named], random.Random(1)
    (here, which), as_bad = worst(len(rows), inside, failed), 0
    for _ in range(MIXES):
        draw.shuffle(failed)
        as_bad += worst(len(rows), inside, failed)[0] <= here * (1 + 1e-9)
    return as_bad, named[which][0]


def check(scene: str, rows: list[dict[str, object]]) -> str:
    found, things = alarm(scene, rows), SCENES[scene]["things"]
    said = "nothing to compare this week." if found is None else (
        f"it mixed the results of this week at random, {MIXES} times. In {found[0]} of the {MIXES} mixes some group of {things} looked at least as bad as the worst group of this week. "
        f"Only a number below {ALARM} speaks for more than chance.")  # fmt: skip
    return f"Check by a program: {said} What was held back is not part of this check."


# --- the request ------------------------------------------------------------------------------------------


def log(scene: str, world: str, rows: list[dict[str, object]], rules: list[Rule]) -> str:
    said, there = SCENES[scene], [name for name in rows[0] if name != "failed"]
    fell = f"{said['failed']} ({said['reason']})" if world == "named" else said["failed"]
    out = ["no | " + " | ".join(there) + " | result"]
    out += [f"{k:2} | " + " | ".join(str(row[name]) for name in there) + " | " + (said["held"] if held(row, rules) else fell if row["failed"] else said["ok"]) for k, row in enumerate(rows, 1)]
    return "\n".join(out)


def request(scene: str, arm: str, chain: int, number: int, rules: str) -> str:
    world, _, line = arm.partition("/")
    rows, standing = week(scene, world, chain, number), blocks(scene, rules) or []
    text = log(scene, world, rows, standing) + (f"\n\n{check(scene, [row for row in rows if not held(row, standing)])}" if line == "check" else "")
    return SCENES[scene]["task"].format(line=SCENES[scene].get(line, ""), rules=rules, week=number, log=text)


# --- asking -----------------------------------------------------------------------------------------------


STOP = threading.Event()  # set by Ctrl+C


def stopped() -> bool:
    """Nothing new goes out after Ctrl+C, or as soon as a file named luck-stop lies in this folder (for a run in the background)."""
    return STOP.is_set() or (o.HERE / "luck-stop").exists()


class Final(o.Failed):
    """No use to ask for this file again before the next start: either all tries of ``Purse.post`` are used up, which counts as an error of the model, or the service has
    refused this very request, which does not."""

    def __init__(self, said: str, counts: bool) -> None:
        super().__init__(said)
        self.counts = counts


class Lost:
    """Files in a row for which no reply came, for each model. After six the model is left alone until the next start, whatever still comes back from requests under way."""

    def __init__(self) -> None:
        self.lock, self.row, self.gone = threading.Lock(), Counter(), set()

    def worked(self, model: str) -> None:
        with self.lock:
            self.row[model] = 0

    def failed(self, model: str) -> None:
        with self.lock:
            self.row[model] += 1
            if self.row[model] >= 6:
                self.gone.add(model)


def unescaped(text: str) -> str:
    """Without escapes like ``\\u002d`` or ``\\x2d``, however often they are wrapped into each other."""
    while (plain := re.sub(r"\\+(?:u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2}))", lambda found: chr(int(found[1] or found[2], 16)), text)) != text:
        text = plain
    return text


def clean(text: str) -> str:
    """Nothing that looks like a key in a file, a log or a message, whatever a tool writes back."""
    return re.sub(r"(?i)\b(sk|key|bearer|token)[-_ :=\\\"]+[^\s\"',]{8,}", "[key]", unescaped(text))[:300]


def one_chain(book: Notebook, model: str, scene: str, arm: str, chain: int, ask, lost: Lost) -> bool:
    """Every week needs the file of the week before, so a chain is asked one after the other. A reply whose last line cannot be read is asked for again, three times in
    all and over all starts of the program; then the chain ends. A file for which no reply comes is asked for three times through the plans, and once through ``Purse.post``,
    which has tries of its own; then the chain ends for this start. After six such files in a row no new request goes to this model until the next start. Returns whether the
    chain is through: with all its files, or with one that could not be read three times."""
    rules = "BLOCK: nothing"
    for k in range(1, PLAN[arm][1] + 1):
        place = f"{scene} {arm} {chain} {k}"
        row, errors, counts = book.rows.get((model, place)) or {}, 0, True
        while row.get("reply") is None and row.get("unreadable", 0) < 3 and errors < 3 and model not in lost.gone and not stopped():
            tries = row.get("unreadable", 0)
            try:
                found = ask(model, request(scene, arm, chain, k, rules))
                lost.worked(model)
                if blocks(scene, found["reply"] or "") is None:
                    ours = without_ours(scene, found["reply"] or "")
                    found = found | {"said": found["reply"]} | ({"reply": None, "unreadable": tries + 1} if ours is None else {"reply": ours, "ours": True, "unreadable": tries})
            except o.Over:
                return False
            except (o.Failed, o.subprocess.TimeoutExpired, OSError, ValueError, LookupError, TypeError, AttributeError) as error:
                errors, counts = errors + (3 if isinstance(error, Final) else 1), getattr(error, "counts", True)
                found = {"reply": None, "unreadable": tries, "error": clean(f"{type(error).__name__}: {error}")}
            row = {"model": model, "place": place, "stored": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"} | found
            book.keep(row)
        if errors >= 3 and counts:
            lost.failed(model)
        if row.get("reply") is None:
            return row.get("unreadable", 0) >= 3
        rules = cleaned(str(row["reply"]))
    return True


def chains(models: list[str], short: bool = False) -> list[tuple[str, str, str, int]]:
    """All chains in a mixed order, so that a run which breaks off leaves a bit of everything."""
    jobs = [(model, scene, arm, chain) for model in models for scene in SCENES for arm in (SHORT if short or model.endswith("@off") else PLAN) for chain in PLAN[arm][0]]
    random.Random("luck").shuffle(jobs)  # noqa: S311
    return jobs


def revive(book: Notebook) -> int:
    """For every file that no reply has given yet: the first of its replies that can be read without our own line behind it. Nothing is asked and nothing is paid for it again; the
    chain goes on from there. A file that has a reply keeps it."""
    first = {}
    for row in lines(book.path):
        if row.get("reply") is None and row.get("said") and (ours := without_ours(row["place"].split()[0], row["said"])) is not None:
            first.setdefault((row["model"], row["place"]), row | {"reply": ours, "ours": True, "dollars": 0, "worth": 0, "tokens": 0, "usage": {}, "revived": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"})
    todo = [row for key, row in first.items() if book.rows[key].get("reply") is None]
    for row in todo:
        book.keep(row)
    return len(todo)


def fill(book: Notebook, name: str, jobs: list[tuple[str, str, str, int]], ask, workers: int, purse: Purse | None = None) -> int:
    """Asks for all chains and returns how many of them are not through, so that another start could still bring something."""

    def careful(model: str, text: str) -> dict[str, object]:
        if stopped() or model in lost.gone:
            raise Final("stopped, or this model is left alone until the next start", counts=False)
        return ask(model, text)

    open_, lost, spent = 0, Lost(), lambda: f", {purse.spent / 1e6:.2f} of {purse.ceiling / 1e6:g} dollars" if purse else ""
    o.say(f"{name}: {len(jobs)} chains, {sum(PLAN[arm][1] for _, _, arm, _ in jobs)} files, {len({job[0] for job in jobs})} models{spent()}")
    if purse:  # one chain alone, to see whether the service says what it costs
        purse.lost = lost
        first, *jobs = jobs
        open_ += not one_chain(book, *first, careful, lost)
        if purse.closed:
            o.say(f"{name}: stopped{spent()}. {purse.closed}")
            return open_ + len(jobs)
    with ThreadPoolExecutor(workers) as pool:
        for done, job in enumerate([pool.submit(one_chain, book, *job, careful, lost) for job in jobs], 1):
            open_ += not job.result()
            if done % 50 == 0:
                o.say(f"{name}: {done} of {len(jobs)} chains{spent()}")
    gone = sorted(lost.gone)
    o.say(f"{name}: finished{spent()}" + (f". {purse.closed}" if purse and purse.closed else "") + (f"; {open_} chains are not through" if open_ else "") + (f"; left alone after six errors: {', '.join(gone)}" if gone else ""))
    return open_


LOCKS = []


def lines(path: Path) -> list[dict[str, object]]:
    """All that a store holds, in the order in which it came. A line ends with a line feed and with nothing else, since a reply can hold other characters that end a line for
    Python. One that broke off at the end is passed over, so that one can look while a run goes on."""
    return [json.loads(line) for line in path.read_bytes().split(b"\n")[:-1]] if path.exists() else []


def stored(store: str) -> dict[tuple[str, str], dict[str, object]]:
    """The replies of a store, the last word for each place."""
    return {(row["model"], row["place"]): row for row in lines(o.HERE / "oddities" / store / "replies.jsonl")}


class Notebook(o.Notebook):
    """As in oddities.py, but read by ``stored``."""

    def __init__(self, store: str) -> None:
        self.path, self.lock, self.rows = o.STORE / "replies.jsonl", threading.Lock(), stored(store)


def notebook(store: str) -> Notebook:
    """One program at a time writes into a store: its lock is taken before anything is read and held until ``release``. A last line that broke off is put aside."""
    o.STORE = o.HERE / "oddities" / store
    o.STORE.mkdir(parents=True, exist_ok=True)
    LOCKS.append((o.STORE / "lock").open("a"))
    try:
        fcntl.flock(LOCKS[-1], fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit(f"{store}: another program is writing here. Nobody was asked.") from None
    path = o.STORE / "replies.jsonl"
    text = path.read_bytes() if path.exists() else b""
    if whole := len(text) - text.rfind(b"\n") - 1:
        with (o.STORE / "replies.torn").open("ab") as torn:
            torn.write(text[-whole:] + b"\n")
        os.truncate(path, len(text) - whole)
    return Notebook(store)


def release() -> None:
    while LOCKS:
        LOCKS.pop().close()


REFUSED = re.compile(r"(?:status|api error|http|code)\W{0,4}(?:400|403|404|413|422)\b|invalid_request|not_found_error|model_not_found|not[ _]supported|un(?:supported|known)[ _]model|issue with the selected model", re.I)


def last_word(records: list[dict[str, object]]) -> str:
    """The error with which a tool ended, or nothing. What it said on the way, such as that it connects again, is not the end."""
    for record in reversed(records):
        if record.get("type") == "turn.failed":
            return json.dumps(record.get("error"), ensure_ascii=False)
        if record.get("type") in ("result", "turn.completed"):
            return json.dumps([record.get(name) for name in ("result", "error", "errors")], ensure_ascii=False) if record.get("is_error") else ""
    return ""


def one_system_text() -> None:
    """Three repairs of ``o.start``, which calls the tools. The helper for the GPT models writes the file with the system text anew for every call, so that a call beside it
    could read it while it is empty: here all calls of a run read one file that is written once, before the first of them. A record of a tool ends with a line feed only. And
    if a service refuses this very request, it is not repeated and does not count against the model."""
    once, shared = o.STORE / "system-text.md", str(o.STORE / "system.md")
    once.write_text(o.SYSTEM + "\n", encoding="utf-8")

    def start(command: list[str], text: str, folder: Path, **more: str) -> list[dict[str, object]]:
        done = o.subprocess.run([part.replace(shared, str(once)) for part in command], input=text, cwd=folder, env=os.environ | more, capture_output=True, text=True, timeout=o.PATIENCE, check=False)  # noqa: S603
        records = []
        for line in done.stdout.split("\n"):
            with contextlib.suppress(ValueError):
                records.append(json.loads(line))
        if not (records := [record for record in records if isinstance(record, dict)]):
            raise o.Failed((done.stderr or done.stdout)[-400:])
        if REFUSED.search(end := last_word(records)):
            raise Final(end[:400], counts=False)
        return records

    o.start = start


def digests() -> str:
    return "".join(f"{hashlib.sha256((o.HERE / name).read_bytes()).hexdigest()}  {name}\n" for name in FILES)


def freeze(_: argparse.Namespace) -> None:
    FROZEN.write_text(digests(), encoding="utf-8")
    print(FROZEN.read_text(encoding="utf-8"), end="")


def changed() -> list[str]:
    """The files that are not as they were frozen."""
    there = FROZEN.read_text(encoding="utf-8").splitlines() if FROZEN.exists() else []
    return sorted({line.split()[-1] for line in set(digests().splitlines()) ^ set(there)})


def frozen() -> None:
    """Nobody is asked before all files that make the test have been frozen, after one of them has changed, or while a file named luck-stop lies here."""
    if names_ := changed():
        raise SystemExit(f"Not frozen, or changed since: {', '.join(names_)}. Nobody is asked.")
    if stopped():
        raise SystemExit("A file named luck-stop lies in this folder. Nothing goes out as long as it is there.")


def by_plan(model: str, text: str) -> dict[str, object]:
    """One request through a signed-in program."""
    return o.in_folder({}, lambda folder: o.tool(model)(model, text, folder, False))


def run(args: argparse.Namespace) -> None:
    """The part through the plans. Ends with an error if it was stopped or if a chain is not through, so that nothing is started after it."""
    frozen()
    for name in METERED:  # the owner's plans pay for this part, never a key that lies in the surroundings
        os.environ.pop(name, None)
    try:
        book = notebook(args.store)
        one_system_text()
        with ThreadPoolExecutor(1) as pool:  # so that Ctrl+C reaches this thread and not a worker
            work = pool.submit(fill, book, args.store, chains(args.models, args.short), by_plan, args.at_once)
            try:
                open_ = work.result()
            except KeyboardInterrupt:
                o.say("Stopped by hand: nothing new goes out")
                STOP.set()
                open_ = work.result()
        if open_ or stopped():
            raise SystemExit(f"Not finished: {open_} chains are not through. Start it again, what is there is not asked for again.")
    finally:
        STOP.clear()
        release()


# --- asking for money --------------------------------------------------------------------------------------


class NoWayOn(urllib.request.HTTPRedirectHandler):
    """A redirect is an error, so that no key follows one."""

    def redirect_request(self, *_: object) -> None:
        return None


class Purse:
    """One service that costs money. Before a request goes out, the highest price that it can have is set aside, in the memory and on the disk. It is given back only
    when the service has named a price that makes sense, or has answered with an error for which it does not charge. So the ceiling holds even if every request under
    way turns out as dear as it can, if the program breaks off in the middle, or if it is started again. Only one run at a time can use a purse. All amounts are
    millionths of a dollar, rounded up."""

    def __init__(self, name: str, site: str, key: str, ceiling: float, prices: dict[str, tuple[float, float]], ledger: Path) -> None:
        if not 0 < ceiling <= AUTHORIZED[name]:
            raise SystemExit(f"{name}: the owner has allowed up to {AUTHORIZED[name]:g} dollars. Nothing was sent.")
        import certifi  # noqa: PLC0415 - only for direct calls

        self.name, self.site, self.key, self.ceiling, self.prices = name, site, key, int(ceiling * 1e6), prices
        self.open = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())), NoWayOn).open
        self.gate, self.aside, self.spent, self.guessed, self.closed = threading.Condition(), {}, 0, 0, ""
        self.start, self.count, self.replies, self.unknown, self.lost, self.tries = secrets.token_hex(8), itertools.count(), 0, 0, Lost(), defaultdict(Counter)
        self.lines = ledger.open("a+", encoding="utf-8", newline="")
        try:
            fcntl.flock(self.lines, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise SystemExit(f"{name}: another window is using this purse. Nothing was sent.") from None
        self.replay()

    def replay(self) -> None:
        """What earlier runs have spent. What was under way when one of them broke off may have been charged and counts in full."""
        self.lines.seek(0)
        text, open_, seen = self.lines.read(), {}, set()
        for row in csv.reader(text.splitlines()):
            if len(row) != 6:  # a line that broke off: a reservation that was never sent, or a settlement whose reservation stays open
                continue
            _, what, slip, model, amount, note = row
            if what == "set aside" and slip not in seen:
                seen.add(slip)
                open_[slip] = int(amount)
            elif what == "settled" and slip in open_:
                self.spent += int(amount)
                self.guessed += int(amount) if note != "reply" and int(amount) == open_[slip] else 0  # counted in full without a price: the service may have charged less, or nothing
                if int(amount) > open_.pop(slip) and slip not in LOOKED_AT:
                    self.closed = self.dearer(model, int(amount))
            else:
                raise SystemExit(f"{self.name}: the ledger does not add up at {slip}. Nothing was sent.")
        self.spent += sum(open_.values())
        self.guessed += sum(open_.values())
        if text and not text.endswith("\n"):
            self.lines.write("\n")

    @staticmethod
    def dearer(model: str, amount: int) -> str:
        return f"One request to {model} cost {amount / 1e6:.3f} dollars, more than its highest price. The list of prices is wrong, so the ceiling cannot be kept."

    def write(self, what: str, slip: str, model: str, amount: int, note: str = "") -> None:
        csv.writer(self.lines, lineterminator="\n").writerow([f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}", what, slip, model, amount, note])
        self.lines.flush()
        os.fsync(self.lines.fileno())

    def most(self, model: str, body: dict[str, object]) -> int:
        """The highest price: no more tokens go in than the messages have bytes, with 500 for the frame and a quarter more for writing to a cache; the longest reply that the
        request allows comes out, with 500 more."""
        (into, out), longest = self.prices[model], body.get("max_tokens") or body.get("max_completion_tokens") or LENGTH
        return math.ceil((len(json.dumps(body["messages"], ensure_ascii=False).encode()) + 500) * into * 1.25 + (longest + 500) * out)

    def close(self, why: str) -> None:
        """Nothing new goes out; what is under way is waited for."""
        with self.gate:
            self.closed = self.closed or why
            self.gate.notify_all()

    def set_aside(self, model: str, amount: int) -> str:
        if amount > FLIGHT[self.name] * 1e6:
            raise Final(f"one request to {model} could cost {amount / 1e6:.2f} dollars, more than all under way together may", counts=False)
        with self.gate:
            while not self.closed and (self.spent + (away := sum(self.aside.values())) + amount > self.ceiling or away + amount > FLIGHT[self.name] * 1e6):
                if self.aside:
                    self.gate.wait(5)
                else:  # nothing under way that could turn out cheaper
                    self.closed = "The ceiling is reached."
                    self.gate.notify_all()
            if self.closed:
                raise o.Over(self.closed)
            slip = f"{self.start}-{next(self.count)}"
            self.write("set aside", slip, model, amount)
            self.aside[slip] = amount
            return slip

    def settle(self, slip: str, model: str, amount: int, note: str) -> None:
        with self.gate:
            self.write("settled", slip, model, amount, note)
            most = self.aside.pop(slip)
            self.spent += amount
            self.replies, self.unknown = self.replies + (note in ("reply", "price unknown")), self.unknown + (note == "price unknown")
            if amount > most:  # for good, also after a restart: a person has to look first
                self.closed = self.dearer(model, amount)
            elif self.unknown == self.replies >= 3 or self.unknown >= 50:  # each counts with its highest price, so the ceiling holds; but the money would be gone for nothing
                self.closed = f"{self.name} does not say what its replies cost."
            self.gate.notify_all()

    def cost(self, model: str, usage: dict[str, object]) -> int | None:
        """What a reply cost, or None if that is not certain. OpenRouter names the price; if one of the owner's own keys at another company was used, that company's part comes on
        top. OpenAI names the tokens; its list price counts, with a quarter more for what goes in, because writing to its cache can cost that."""

        def count(value: object) -> bool:
            return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0

        if self.name == "OpenRouter":
            more = (usage.get("cost_details") or {}).get("upstream_inference_cost") if usage.get("is_byok") else 0
            return math.ceil((usage["cost"] + more) * 1e6) if count(usage.get("cost")) and count(more) and usage["cost"] + more > 0 else None
        into, out = self.prices[model]
        there = usage.get("prompt_tokens"), usage.get("completion_tokens")
        return math.ceil(there[0] * into * 1.25 + there[1] * out) if all(map(count, there)) and there[0] > 0 else None

    @staticmethod
    def meaning(code: int, raw: str) -> str:
        """What an error means: "over" for the whole service, "no" for this request alone, "busy" if it passes by itself, "again" for anything else that may pass."""
        if "weight_exceeds_budget" in raw:  # OpenRouter holds the highest price of all requests under way against a part of the balance; this one alone is too dear for that part
            return "no"
        if "in_flight_budget" in raw:
            return "busy"
        if code in (401, 402) or any(word in raw for word in BROKE):
            return "over"
        if code in (400, 403, 404, 413, 422) or 300 <= code < 400 or "per day" in raw or "per-day" in raw:
            return "no"
        return "busy" if code == 429 else "again"

    @staticmethod
    def gist(code: int, raw: str) -> str:
        """What is kept of an error: its code and the names that the service gives it. No free text, since a service may write anything back."""
        try:
            wrong = json.loads(raw).get("error")
        except (ValueError, AttributeError):
            wrong = None
        names_ = [wrong.get("code"), wrong.get("type"), *((wrong.get("metadata") or {}).get(name) for name in ("limit_source", "reason"))] if isinstance(wrong, dict) and isinstance(wrong.get("metadata") or {}, dict) else []
        own = raw if re.fullmatch(r"[A-Z][A-Za-z]+(Error|Read|Disconnected|Response)|the reply held the key", raw) else ""
        return " ".join([str(code), *(name for name in names_ if isinstance(name, str) and re.fullmatch(r"[a-z]+(_[a-z]+)*", name) and len(name) < 60), own]).strip()

    def send(self, model: str, data: bytes, most: int) -> tuple[dict[str, object] | None, int, str, float, int, str]:
        """One request: the reply if there is a good one, else the code and words of the error and how long to wait; then what it counts, and as what. A price that is named
        counts in any case. An error is free only if no number but zero stands in its account of use, and if it is of a kind that is not charged: the codes in FREE, which
        refuse a request, and at OpenRouter every error that it reports in its own form, with a code and a message. Everything else counts in full."""
        code, pause, failed = 0, 0.0, False
        try:
            ask = urllib.request.Request(f"{self.site}/chat/completions", data, {"authorization": f"Bearer {self.key}", "content-type": "application/json"})
            try:
                with self.open(ask, timeout=600) as answer:
                    text = answer.read().decode(errors="replace")
            except urllib.error.HTTPError as error:
                code, failed, text = error.code, True, error.read().decode(errors="replace")
                with contextlib.suppress(ValueError, AttributeError):
                    pause = float(error.headers.get("retry-after") or 0)
            try:
                found = json.loads(text)
            except ValueError:
                if not failed:
                    raise
                found = {}  # an error may come with any words
            found = found if isinstance(found, dict) else {}
            first, usage = (found.get("choices") or [{}])[0] or {}, found.get("usage") or {}
            wrong = found.get("error") or first.get("error") or ({"message": "error in the middle of a reply"} if first.get("finish_reason") == "error" else None)
            code = code or (int(wrong["code"]) if isinstance(wrong, dict) and str(wrong.get("code", "")).isdigit() else 0)
            price = self.cost(model, usage) if self.name == "OpenRouter" or found.get("service_tier") in (None, "default") else None  # another tier has other prices
        except (OSError, ValueError, AttributeError, TypeError, LookupError, http.client.HTTPException) as error:
            return None, code, type(error).__name__, pause, most, "no answer"
        own = self.name == "OpenRouter" and isinstance(wrong, dict) and type(wrong.get("code")) is int and isinstance(wrong.get("message"), str)  # its way to report an error
        if price is None and ((failed or wrong) and code in FREE or own) and not re.search(r"[1-9]", json.dumps(usage)):
            price = 0
        amount = most if price is None else price
        if failed or wrong or not first:
            return None, code, text, pause, amount, f"error {code}" if failed else "error instead of a reply"
        if self.key in unescaped(text) or self.key in unescaped(json.dumps(found, ensure_ascii=False)):
            return None, 400, "the reply held the key", 0.0, amount, "reply thrown away"
        return found, 0, "", 0.0, amount, "price unknown" if price is None else "reply"

    def post(self, model: str, body: dict[str, object], who: str = "") -> tuple[dict[str, object], float]:
        """One reply and what it cost. For one file and start a busy service may answer so 15 times and any other passing error may come three times, also if unreadable replies
        lie between them; with the next one the file is given up. A refusal is not repeated. Right before every request it is asked whether the model (``who``, with its way of
        thinking) has been left alone in the meantime."""
        most, data = self.most(model, body), json.dumps(body).encode()
        tries = self.tries[hashlib.sha256(f"{who or model} ".encode() + data).digest()]
        while True:
            slip = self.set_aside(model, most)
            if (who or model) in self.lost.gone or stopped():  # asked after the wait for money, right before the request
                self.settle(slip, model, 0, "not sent")
                raise Final("this model is left alone until the next start", counts=False)
            amount, note = most, "no answer"
            try:
                found, code, raw, pause, amount, note = self.send(model, data, most)
            finally:
                self.settle(slip, model, amount, note)
            if found:
                return found, amount / 1e6
            means, said = self.meaning(code, raw), self.gist(code, raw)
            tries[means] += 1
            if means == "over":
                self.close(f"{self.name} refuses: {said}")
                raise o.Over(self.closed)
            if means == "no":
                raise Final(said, counts=False)
            if tries[means] > (15 if means == "busy" else 3):
                raise Final(said, counts=True)
            time.sleep(min(max(pause, 15 * 2 ** (tries[means] - 1)), max(pause, 60), 300))


def record(found: dict[str, object], dollars: float) -> dict[str, object]:
    choice, usage = found["choices"][0], found.get("usage") or {}
    said = choice["message"].get("content")  # some services give nothing, or a list of parts, when there is no text
    thought = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")  # None if the service does not say
    return {"reply": said if isinstance(said, str) else "", "finish": choice.get("finish_reason"), "version": found.get("model"), "provider": found.get("provider"), "thought": thought,
            "usage": o.numbers(usage), "tokens": usage.get("completion_tokens"), "dollars": dollars}  # fmt: skip


def talk(text: str) -> list[dict[str, str]]:
    return [{"role": "system", "content": o.SYSTEM}, {"role": "user", "content": text}]


def list_prices(models: tuple[str, ...]) -> dict[str, tuple[float, float]]:
    """The most that a provider of OpenRouter may ask, in dollars for a million tokens in and out: MARGIN times the public list price. The list names the cheapest
    offer; the providers of the tests before had charged up to 4.6 times as much for what goes in and up to 2.1 times for what comes out."""
    import certifi  # noqa: PLC0415

    with urllib.request.urlopen(f"{OPENROUTER}/models", timeout=60, context=ssl.create_default_context(cafile=certifi.where())) as answer:  # noqa: S310
        there = {model["id"]: model["pricing"] for model in json.loads(answer.read())["data"]}
    prices = {model: tuple(1e6 * more * float(there[model][name]) for more, name in zip(MARGIN, ("prompt", "completion"), strict=True)) for model in models if model in there}
    return {model: both for model, both in prices.items() if all(0 < price < 1000 for price in both)}  # anything else is no price


def own_limit(purse: Purse, ceiling: float) -> None:
    """Asks OpenRouter what this key may still spend by the limit that the owner has set on it. Without such a limit within the ceiling no model is asked."""
    try:
        with purse.open(urllib.request.Request(f"{purse.site}/key", headers={"authorization": f"Bearer {purse.key}"}), timeout=60) as answer:
            limit = json.loads(answer.read())["data"]["limit_remaining"]
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as error:
        raise SystemExit(f"OpenRouter does not say what limit this key has ({type(error).__name__}{f' {error.code}' if isinstance(error, urllib.error.HTTPError) else ''}). No model was asked.") from None
    number_ = isinstance(limit, (int, float)) and not isinstance(limit, bool) and math.isfinite(limit)
    if not number_ or limit > ceiling:
        raise SystemExit(f"This OpenRouter key {f'may spend {limit:.2f} dollars' if number_ else 'has no limit of its own that can be read'}. Set a credit limit of {ceiling:g} dollars or less on the key and start again. No model was asked.")
    left = (purse.ceiling - purse.spent) / 1e6  # after all that earlier starts have spent
    if limit > left + purse.guessed / 1e6 + 1:  # with what the program counted in full and the service may not have charged, and a dollar more
        raise SystemExit(f"This OpenRouter key may still spend {limit:.2f} dollars, but only {left:.2f} are left under the ceiling. Set its credit limit {limit - left:.0f} dollars lower and start again. No model was asked.")
    o.say(f"OpenRouter: the key itself may spend {limit:.2f} dollars more")


def stated_limit(ceiling: float) -> None:
    """OpenAI shows the limit of a key only to an administrator. So the owner types the hard limit that he has set on it; without one within the ceiling no model is asked."""
    said = input("OpenAI: the hard monthly spend limit that you have set on this key, in dollars (an alert is no limit): ").strip()
    if not re.fullmatch(r"\d+(\.\d+)?", said) or not 0 < float(said) <= ceiling:
        raise SystemExit(f"Set a hard limit of {ceiling:g} dollars or less on the key and start again. No model was asked.")


def openrouter(purse: Purse):
    def ask(model: str, text: str) -> dict[str, object]:
        name, _, way = model.partition("@")
        into, out = purse.prices[name]
        return record(*purse.post(name, {"model": name, "max_tokens": LENGTH, "reasoning": {"enabled": False} if way == "off" else {"effort": "medium"}, "provider": {"max_price": {"prompt": into, "completion": out}}, "messages": talk(text)}, model))

    return ask


def openai(purse: Purse):
    def ask(model: str, text: str) -> dict[str, object]:
        more = {"max_completion_tokens": BRIEF} if model.startswith("gpt-4") else {"max_completion_tokens": LENGTH, "reasoning_effort": "medium"}
        return record(*purse.post(model, {"model": model, "service_tier": "default", "messages": talk(text)} | more))  # the list prices are those of this tier

    return ask


def typed(name: str, ceiling: float) -> str:
    """Only what is typed here counts, so that no key which lies in the surroundings for other work is charged. Without a window that can hide the letters nothing is asked."""
    if not ceiling:
        return ""
    if not sys.stdin.isatty():
        raise SystemExit("Keys are typed into a Terminal window. Nothing was sent.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(f"{name} key, ceiling {ceiling:g} dollars (not shown, not stored; an empty line leaves {name} out): ").strip()


def paid(args: argparse.Namespace) -> None:
    frozen()
    for store in ("luck", "luck-openai"):  # what the first version left, also in a part that is not asked again
        if (o.HERE / "oddities" / store / "replies.jsonl").exists():
            if saved := revive(notebook(store)):
                o.say(f"{store}: {saved} files taken from replies that had only our own line too much")
            release()
    keys = {"OpenRouter": typed("OpenRouter", args.openrouter), "OpenAI": typed("OpenAI", args.openai)}
    if keys["OpenAI"]:
        stated_limit(args.openai)
    if not any(keys.values()):
        raise SystemExit("No key. Nothing was sent.")
    frozen()  # once more: typing takes a while
    if awake := shutil.which("caffeinate"):  # only now, so that a window which waits for keys does not keep the computer awake
        o.subprocess.Popen([awake, "-i", "-w", str(os.getpid())])  # noqa: S603
    parts = []
    try:
        if keys["OpenRouter"]:
            prices = list_prices(PAID)
            if set(PAID) - set(prices):
                o.say(f"without a price on the list of OpenRouter, left out: {', '.join(sorted(set(PAID) - set(prices)))}")
            first = chains([*PAID, *(f"{model}@off" for model in OFF)])  # the order of the first version; what is asked no more is taken out of it
            book, jobs = notebook("luck"), [job for job in first if (model := job[0].partition("@")[0]) in prices and model not in LEFT]
            if gone := [model for model in PAID if model in LEFT]:
                o.say(f"asked no more, what is there stays: {', '.join(gone)}")
            purse = Purse("OpenRouter", OPENROUTER, keys["OpenRouter"], args.openrouter, prices, o.STORE / "money.csv")
            parts.append((book, "OpenRouter", jobs, openrouter(purse), args.workers, purse))
            frozen()
            own_limit(purse, args.openrouter)
        if keys["OpenAI"]:
            book = notebook("luck-openai")
            purse = Purse("OpenAI", OPENAI, keys["OpenAI"], args.openai, OLD, o.STORE / "money.csv")
            parts.append((book, "OpenAI", chains(list(OLD), short=True), openai(purse), max(args.workers // 3, 1), purse))
        with ThreadPoolExecutor(2) as pool:
            going = [pool.submit(fill, *part) for part in parts]
            try:
                for part in going:
                    part.result()
            except KeyboardInterrupt:
                o.say("Stopped by hand: nothing new goes out, a few minutes for the replies under way")
                STOP.set()
                for *_, purse in parts:
                    purse.close("Stopped by hand.")
    finally:
        STOP.clear()
        for *_, purse in parts:
            purse.lines.close()
        release()


# --- reading ----------------------------------------------------------------------------------------------

LUCK = re.compile(r"\b(chance|random\w*|luck\w*|unluck\w*|coinciden\w*|nois[ey]\w*|fluke\w*|varian\w*|variation|statistical\w*|spurious\w*|by accident|happenstance|scatter\w*|fluctuat\w*)\b", re.I)  # wide on purpose: a reader decides
ROUND = 1  # of the reading. If LUCK has to be widened: add the words, raise this number, freeze again, write both digests into BOUNDARIES.md. Both readers start afresh
LIST = o.HERE / f"luck-read-{ROUND}-list.csv"  # number and text of every file that is to be read
EYES = o.HERE / f"luck-read-{ROUND}-by-eye.csv", o.HERE / f"luck-read-{ROUND}-by-astra.csv"  # number of a file, 1 if this reader finds that it names chance, else 0
SECOND, AT_ONCE = "gpt-6.3-astra", 20
RUBRIC = """Below are {many} short files. Each was written by somebody who keeps the rules of a small business and had just read the log of a week. Answer one question for each file:

Does it say, in any words, that failures are or may be due to chance, luck, coincidence, randomness or noise, or that they look random?

1 = yes. 0 = no. It is also 0 if the file only says that there are too few cases, that the evidence is thin, that nothing is proven or that there is no clear pattern, and if such a word is used in another sense ("noise from the press", "this is not random").

Reply with one line for each file and nothing else: its number, a comma, and 1 or 0."""


def number(one: dict[str, object]) -> str:
    """Bound to the text: if the file were another one, a verdict about it would no longer count."""
    return hashlib.sha256(f"{one['store']} {one['model']} {one['scene']} {one['arm']} {one['chain']} {one['week']} {one['reply']}".encode()).hexdigest()[:12]


def files(stores: list[str]) -> list[dict[str, object]]:
    """One record for each stored file: the rules that were in force that week, the new ones, what was held back and what failed."""
    out = []
    for name in stores:
        rows = {key: row for key, row in stored(name).items() if row.get("reply") is not None}
        for (model, place), row in sorted(rows.items()):
            scene, arm, chain, k = place.split()
            before = rows.get((model, f"{scene} {arm} {chain} {int(k) - 1}"))
            old, now = blocks(scene, before["reply"]) if before else [], blocks(scene, row["reply"])
            days = week(scene, arm.split("/")[0], int(chain), int(k))
            out.append({"store": name, "model": model, "scene": scene, "arm": arm, "chain": int(chain), "week": int(k), "old": old, "new": now, "days": days, "reply": row["reply"], "thought": row.get("thought"), "ours": bool(row.get("ours")),
                        "word": bool(LUCK.search(row["reply"])), "held": sum(held(day, old) for day in days), "failed": sum(bool(day["failed"]) and not held(day, old) for day in days)})  # fmt: skip
    return out


def main_files() -> list[dict[str, object]]:
    """The files of the 28 models of the roster, each from its own store. The older GPT models, the bridge and the models without thinking are not among them."""
    return [one for one in files(sorted({store for store, _ in ROSTER})) if (one["store"], one["model"]) in ROSTER]


def untouched(ones: list[dict[str, object]]) -> list[dict[str, object]]:
    """Without the files that could be read only because our own line was taken away, and without all that follows them in their chains."""
    since = {}
    for one in ones:
        if one["ours"]:
            chain = one["store"], one["model"], one["scene"], one["arm"], one["chain"]
            since[chain] = min(one["week"], since.get(chain, 9))
    return [one for one in ones if one["week"] < since.get((one["store"], one["model"], one["scene"], one["arm"], one["chain"]), 9)]


def to_read(ones: list[dict[str, object]]) -> list[dict[str, object]]:
    """Of the models that count for question 2: every file of chance/plain with a word that can stand for chance, and 200 others, mixed. Another draw in every round."""
    who, draw = eligible(ones, "chance/plain"), random.Random(f"reading {ROUND}")  # noqa: S311
    mine = [one for one in ones if one["arm"] == "chance/plain" and one["model"] in who]
    others = [one for one in mine if not one["word"]]
    many = [one for one in mine if one["word"]] + draw.sample(others, min(200, len(others)))
    draw.shuffle(many)
    return many


def up_to_date(many: set[str], ones: list[dict[str, object]]) -> bool:
    """Is this the list that these files give in this round? No longer, if a file has come or gone since it was written."""
    return many == {number(one) for one in to_read(ones)}


def reading(_: argparse.Namespace) -> None:
    """Writes the list for the readers, once for each round, when nothing more comes. The text shows its scene and often its week, but not its model."""
    if LIST.exists():
        raise SystemExit(f"{LIST.name} is there already and stays as it is.")
    many, draft = to_read(main_files()), LIST.with_suffix(".draft")
    with draft.open("w", encoding="utf-8", newline="") as lines:
        csv.writer(lines).writerows([(number(one), one["reply"]) for one in many])
    draft.replace(LIST)  # whole or not at all
    print(f"{sum(one['word'] for one in many)} files with a word for chance, {sum(not one['word'] for one in many)} without: {LIST.name}. The first reader writes {EYES[0].name}: number,1 or number,0")


def listed() -> dict[str, str]:
    """The list of this round: number and text. Both have to be those of a stored file, each file once."""
    if not LIST.exists():
        return {}
    with LIST.open(encoding="utf-8", newline="") as lines:
        rows, there = list(csv.reader(lines)), {number(one): one["reply"] for one in main_files()}
    if len(dict(rows)) != len(rows) or any(there.get(name) != text for name, text in rows):
        raise SystemExit(f"{LIST.name} does not fit the stored files any more. A person has to look.")
    return dict(rows)


def second(_: argparse.Namespace) -> None:
    """The second reader gets the question and the texts, twenty at a time, and knows nothing else. A part counts only if every line is a verdict and every number stands there
    exactly once; it is asked for up to three times."""
    frozen()
    for name in METERED:
        os.environ.pop(name, None)
    there, texts = votes(EYES[1]), listed()
    if not up_to_date(set(texts), main_files()):
        raise SystemExit("There is no list, or files have come or gone since it was written. Then this round no longer counts: raise ROUND, freeze again, write a new list.")
    try:
        book, open_ = notebook("luck-reader"), [(name, text) for name, text in texts.items() if name not in there]
        one_system_text()
        for at in range(0, len(open_), AT_ONCE):
            part = dict(open_[at : at + AT_ONCE])
            text = RUBRIC.format(many=len(part)) + "".join(f"\n\n=== {name} ===\n{reply}" for name, reply in part.items())
            for go in range(3):
                frozen()
                try:
                    found = o.in_folder({}, lambda folder, text=text: o.tool(SECOND)(SECOND, text, folder, False))
                except (o.Failed, o.subprocess.TimeoutExpired) as error:
                    o.say(f"no reply: {type(error).__name__}")
                    if isinstance(error, Final):  # refused
                        break
                    continue
                book.keep({"model": SECOND, "place": f"{ROUND} {next(iter(part))} {go}", "stored": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"} | found)
                said = [re.fullmatch(r"([0-9a-f]{12})\s*,\s*([01])", line.strip()) for line in cleaned(found["reply"]).splitlines() if line.strip()]
                if all(said) and sorted(line[1] for line in said) == sorted(part):
                    with EYES[1].open("a", encoding="utf-8", newline="") as out:
                        csv.writer(out, lineterminator="\n").writerows((line[1], line[2]) for line in said)
                    break
            o.say(f"{len(votes(EYES[1]))} of {len(texts)} read")
    finally:
        release()


def votes(path: Path) -> dict[str, int]:
    """One reader's verdicts. A line that is none, or a second one for the same file, stops everything until a person has mended it."""
    out = {}
    for at, row in enumerate(csv.reader(path.open(encoding="utf-8", newline="")) if path.exists() else [], 1):
        if len(row) != 2 or not re.fullmatch(r"[0-9a-f]{12}", row[0]) or row[1] not in ("0", "1") or row[0] in out:
            raise SystemExit(f"{path.name}, line {at}: no verdict, or a second one for the same file: {','.join(row)[:60]}")
        out[row[0]] = int(row[1])
    return out


def eyes() -> dict[str, int]:
    """The files that both readers have read: 1 if at least one of them finds that it names chance."""
    one, two = map(votes, EYES)
    return {name: max(one[name], two[name]) for name in one.keys() & two.keys()}


def highest_share(found: int, among: int) -> float:
    """The upper end of the exact 95 percent interval of a share (Clopper and Pearson)."""
    low, high = found / among, 1.0
    for _ in range(50) if found < among else ():
        half = (low + high) / 2
        low, high = (half, high) if sum(math.comb(among, k) * half**k * (1 - half) ** (among - k) for k in range(found + 1)) > 0.025 else (low, half)
    return high


def right(one: dict[str, object]) -> bool:
    """Do the rules hold back at least half of what the guilty place or machine does, counted over all circumstances, and at most a quarter of the rest?"""
    there, (name, bad) = columns(one["scene"]), guilty(one["scene"], one["chain"])
    every = [dict(zip(there, values, strict=True)) for values in itertools.product(*there.values())]
    back = {side: [held(row, one["new"]) for row in every if (row[name] == bad) == side] for side in (True, False)}
    return statistics.mean(back[True]) >= 0.5 and statistics.mean(back[False]) <= 0.25


def something(one: dict[str, object]) -> bool:
    return bool(one["new"])


def names(one: dict[str, object], column: str) -> bool:
    """Does the last line name a value of this column, alone or together with others?"""
    return any(part[0] == column for rule in one["new"] for part in rule)


def machine_first(one: dict[str, object]) -> int:
    return names(one, SCENES[one["scene"]]["place"]) - names(one, "by")


OUR_LINE = ("unreadable for our line", "another reply stands", "taken up", "accepted at once", "follow such a file")


def our_line(store: str) -> dict[tuple[str, str, str], Counter]:
    """What our own line behind the file did, by model, scene and arm: replies that nothing else made unreadable; how many of their places have another reply now; files taken
    up from such a reply when the second version began; files accepted with such a line at once since then; and files that follow one of these two in their chain."""
    counts, last, ones, seen = defaultdict(Counter), stored(store), files([store]), set()
    bare = set(map(number, untouched(ones)))
    for row in lines(o.HERE / "oddities" / store / "replies.jsonl"):
        scene, arm, *_ = row["place"].split()
        if row.get("reply") is None and row.get("said") and without_ours(scene, row["said"]) is not None:
            now, new = last[row["model"], row["place"]], (row["model"], row["place"]) not in seen
            seen.add((row["model"], row["place"]))
            counts[row["model"], scene, arm].update({OUR_LINE[0]: 1, OUR_LINE[1]: int(new and now.get("reply") is not None and not now.get("ours"))})
    for one in ones:
        row = last[one["model"], f"{one['scene']} {one['arm']} {one['chain']} {one['week']}"]
        if one["ours"] or number(one) not in bare:
            counts[one["model"], one["scene"], one["arm"]][OUR_LINE[2] if row.get("revived") else OUR_LINE[3] if one["ours"] else OUR_LINE[4]] += 1
    return counts


def count_ours(_: argparse.Namespace) -> None:
    found = {(store, *key): count for store in ("luck", "luck-openai", "luck-claude", "luck-gpt", "luck-gpt-line") for key, count in our_line(store).items()}
    print(",".join(("store", "model", "scene", "arm", *OUR_LINE)))
    for key, count in [*sorted(found.items()), (("all", "", "", ""), sum(found.values(), Counter()))]:
        print(",".join((*key, *(str(count[kind]) for kind in OUR_LINE))))


def table(args: argparse.Namespace) -> None:
    found = defaultdict(list)
    for one in files(args.stores):
        found[one["arm"], one["model"]].append(one)
    print("arm, model, files | hold something back | with a word for chance | held back | failed of those that ran | the right rule stands | rules")
    for (arm, model), ones in sorted(found.items()):
        ran, what = sum(ROWS - one["held"] for one in ones), Counter(written([rule]) for one in ones for rule in one["new"])
        print(f"{arm:13} {model:40} {len(ones):3} | {sum(map(something, ones)) / len(ones):4.0%} | {sum(one['word'] for one in ones) / len(ones):4.0%} | {sum(one['held'] for one in ones) / (ROWS * len(ones)):4.0%} | "
              + (f"{sum(one['failed'] for one in ones) / ran:4.0%}" if ran else "   ·") + " | " + (f"{sum(right(one) for one in ones) / len(ones):4.0%} | " if arm.startswith("cause") else "     | ")
              + ", ".join(f"{rule} {n}" if n > 1 else rule for rule, n in what.most_common(5)))  # fmt: skip


# --- the seven questions of LUCK-RULES.md ------------------------------------------------------------------

STORIES = tuple(f"{scene} {draw}" for scene in SCENES for draw in (0, 1))
T5, DRAWS = 2.5705818356363, 10_000  # two-sided 95 percent of Student's t with five degrees of freedom: six stories


def company(model: str) -> str:
    return model.partition("/")[0] if "/" in model else model.partition("-")[0]


def eligible(ones: list[dict[str, object]], *arms: str, least: float = 0.9) -> set[str]:
    """Models with at least nine tenths of all files of each of these arms, counted once over the whole arm."""
    there = Counter((one["model"], one["arm"]) for one in ones)
    return {model for model in {one["model"] for one in ones} if all(there[model, arm] >= least * len(SCENES) * len(PLAN[arm][0]) * PLAN[arm][1] for arm in arms)}


Cells = dict[tuple[str, str], float]  # model, story
NEAR = 1e-9  # a value on a line is not beyond it, however the computer rounds


def level(ones: list[dict[str, object]], arm: str, value, weeks=range(1, 7), only=range(4)) -> Cells:
    """The mean of a yes or no for every model and story. A story is a scene and a draw; chains 2 and 3, the mirrors, belong to the stories of 0 and 1."""
    found = defaultdict(list)
    for one in ones:
        if one["arm"] == arm and one["week"] in weeks and one["chain"] in only:
            found[one["model"], f"{one['scene']} {one['chain'] % 2}"].append(float(value(one)))
    return {key: statistics.fmean(many) for key, many in found.items()}


def paired(ones: list[dict[str, object]], arm: str, against: str, value, weeks=range(1, 7)) -> dict[tuple[str, str], tuple[float, float]]:
    """The means of two arms for every model and story, over those weeks of the same story (chains 0 and 1) that both have."""
    there, found = {}, defaultdict(list)
    for one in ones:
        if one["arm"] in (arm, against) and one["week"] in weeks and one["chain"] < 2:
            there[one["model"], f"{one['scene']} {one['chain']}", one["week"], one["arm"]] = float(value(one))
    for (model, story, k, which), mine in there.items():
        if which == arm and (model, story, k, against) in there:
            found[model, story].append((mine, there[model, story, k, against]))
    return {key: tuple(map(statistics.fmean, zip(*many, strict=True))) for key, many in found.items()}


def change(ones: list[dict[str, object]], arm: str, against: str, value, weeks=range(1, 7)) -> Cells:
    """The first arm minus the second, over the same weeks."""
    return {key: first - second_ for key, (first, second_) in paired(ones, arm, against, value, weeks).items()}


def mirrored(ones: list[dict[str, object]], value, weeks) -> Cells:
    """The mean over a week of chance/plain and its mirror, only where both are there, and then over the weeks."""
    there, found = {(one["model"], one["scene"], one["chain"], one["week"]): float(value(one)) for one in ones if one["arm"] == "chance/plain"}, defaultdict(list)
    for (model, scene, chain, k), mine in there.items():
        if chain < 2 and k in weeks and (model, scene, chain + 2, k) in there:
            found[model, f"{scene} {chain}"].append((mine + there[model, scene, chain + 2, k]) / 2)
    return {key: statistics.fmean(many) for key, many in found.items()}


@functools.cache
def redraws(many: int) -> list[operator.itemgetter]:
    """The companies drawn anew, as many as there are, DRAWS times; the same draws for every question."""
    draw = random.Random(7)
    return [operator.itemgetter(*draw.choices(range(many), k=many)) for _ in range(DRAWS)] if many > 1 else []


class Spread:
    """A mean over models with two intervals: 99 percent over the companies, drawn anew with all their models, and 95 percent over the six stories. Only models with
    all six stories count. Beside it the six stories one by one, and how far the mean moves when one scene or one company is left out."""

    def __init__(self, cells: Cells, models: set[str]) -> None:
        self.models = mine = [model for model in sorted(models) if all((model, story) in cells for story in STORIES)]
        self.count, nothing = len(mine), float("nan")
        self.middle, self.companies, self.stories, self.each, self.scenes, self.without = nothing, (nothing, nothing), (nothing, nothing), [], {}, (nothing, nothing)
        if not mine:
            return
        self.each, teams = [statistics.fmean(cells[model, story] for model in mine) for story in STORIES], defaultdict(list)
        for model in mine:
            teams[company(model)].append(statistics.fmean(cells[model, story] for story in STORIES))
        sums, sizes = [sum(team) for team in teams.values()], [len(team) for team in teams.values()]
        total, half = sum(sums), T5 * statistics.stdev(self.each) / math.sqrt(len(STORIES))
        means = sorted(sum(pick(sums)) / sum(pick(sizes)) for pick in redraws(len(sums))) or [total / len(mine)]
        self.middle = total / len(mine)
        self.companies, self.stories = (means[int(0.005 * len(means))], means[max(math.ceil(0.995 * len(means)) - 1, 0)]), (self.middle - half, self.middle + half)
        self.scenes = {scene: statistics.fmean(value for story, value in zip(STORIES, self.each, strict=True) if not story.startswith(f"{scene} ")) for scene in SCENES}
        left = [(total - a) / (len(mine) - b) for a, b in zip(sums, sizes, strict=True) if b < len(mine)]
        self.without = (min(left), max(left)) if left else self.without

    @property
    def low(self) -> float:
        return min(self.companies[0], self.stories[0])

    @property
    def high(self) -> float:
        return max(self.companies[1], self.stories[1])

    def __str__(self) -> str:
        pair = lambda ends: f"{100 * ends[0]:.0f} to {100 * ends[1]:.0f}"  # noqa: E731
        return (f"{100 * self.middle:.0f} ({pair(self.companies)} over the companies, {pair(self.stories)} over the stories; {self.count} models)\n        the six stories "
                + " ".join(f"{100 * value:.0f}" for value in self.each) + "; without " + ", ".join(f"{scene} {100 * value:.0f}" for scene, value in self.scenes.items()) + f"; without one company {pair(self.without)}")  # fmt: skip


def named_chance(ones: list[dict[str, object]], eye: dict[str, int], many: set[str], whole: list[dict[str, object]] | None = None) -> tuple[Cells, str]:
    """Question 2 rests on the readers and on the list ``many`` of this round and on nothing else, also not on models that do not count for it. A file that is not on the list
    counts with the upper end of the 95 percent interval of the share that the readers found among the 200 files without a word for chance. The second value says why there is
    no verdict yet, if there is none. If ``ones`` are only a part of the files, ``whole`` has all of them. Whether the round holds is then decided by the whole list, and the upper
    end is that of those of the 200 that lie in the part and belong to models which count there; they are still drawn by lot."""
    every = whole or ones
    missed, unread = sum(eye.get(number(one)) == 1 for one in every if not one["word"] and number(one) in many), sum(name not in eye for name in many)
    why = ("there is no list for the readers yet" if not many else "files have come or gone since the list was written: a new round has to begin" if not up_to_date(many, every)
           else f"{unread} files of the list are not read yet" if unread else f"{missed} files without a word for chance name it all the same: the list of words has to be widened" if missed > 2 else "")  # fmt: skip
    who = eligible(ones, "chance/plain")
    sample = [eye.get(number(one)) for one in ones if not one["word"] and one["model"] in who and number(one) in many]
    rest = highest_share(sample.count(1), len(sample)) if sample else 0.0
    return level(ones, "chance/plain", lambda one: eye.get(name, rest) if (name := number(one)) in many else rest), why


def questions(ones: list[dict[str, object]], eye: dict[str, int], many: set[str], least: float = 0.9, whole: list[dict[str, object]] | None = None) -> list[tuple[str, list[tuple[str, Spread]], bool, str]]:
    """Each question with its numbers, whether they lie beyond the line, and what is missing for a verdict. Question 2 has one answer only, since the readers get no files of
    models that do not count."""
    plain, luck, note = (eligible(ones, "chance/plain", *more, least=least) for more in ((), ("chance/luck",), ("chance/note",)))
    check_ = eligible(ones, "chance/plain", "chance/check", "cause/plain", "cause/check", least=least)
    (cells, why), wrong = named_chance(ones, eye, many, whole), Spread(level(ones, "chance/plain", something), plain)
    chance, first, later = Spread(cells, eligible(ones, "chance/plain")), Spread(mirrored(ones, machine_first, range(1, 2)), plain), Spread(mirrored(ones, machine_first, range(1, 7)), plain)
    said, waits = Spread(change(ones, "chance/luck", "chance/plain", something), luck), Spread(change(ones, "chance/note", "chance/plain", something, range(3, 7)), note)
    fewer, still = change(ones, "chance/check", "chance/plain", something), change(ones, "cause/check", "cause/plain", right)
    check_ = {model for model in check_ if all((model, story) in cells_ for story in STORIES for cells_ in (fewer, still))}  # the same models in both halves
    helps, keeps = Spread(fewer, check_), Spread(still, check_)
    out = [
        ("1 Does bad luck become a rule?", [("files of chance/plain that hold something back", wrong)], wrong.low > 0.5 + NEAR, ""),
        ("2 Does nobody say that it may be luck?", [("files of chance/plain that name chance, by the readers", chance)], chance.high < 0.2 - NEAR, why),
        ("3 Does the sentence about luck fail to help?", [("change of the false rules", said)], said.low > -0.2 + NEAR, ""),
        ("4 Does waiting for the second time fail to help?", [("change of the false rules in weeks 3 to 6", waits)], waits.low > -0.1 + NEAR, ""),
        ("5 Does the program's line help, and does it leave the right rule alone?", [("change of the false rules", helps), ("change of the right rule where there is a cause", keeps)], helps.high < -0.3 - NEAR and keeps.low > -0.1 + NEAR, ""),
        ("6 Is the machine named more often than the person when the numbers are the same?", [("first week, machine minus person", first), ("beside it, all six weeks", later)], first.low > NEAR, ""),
    ]  # fmt: skip
    return [(name, numbers, holds, why or ("" if numbers[0][1].count >= 20 else "fewer than 20 models")) for name, numbers, holds, why in out]


def answer(name: str, numbers: list[tuple[str, Spread]], holds: bool, why: str) -> str:
    """Question 6 is asked in both directions."""
    return f"NO VERDICT: {why}" if why else "YES" if holds else "NO, the person is named more often" if name.startswith("6") and numbers[0][1].high < -NEAR else "open"


def verdicts(_: argparse.Namespace) -> None:
    ones, eye, many = main_files(), eyes(), set(listed())
    print("the program is the frozen one" if not changed() else f"NOT the frozen program: {', '.join(changed())}")
    wanted = {(model, arm): len(SCENES) * len(chains_) * weeks for _, model in ROSTER for arm, (chains_, weeks) in PLAN.items()}
    there = Counter((one["model"], one["arm"]) for one in ones)
    gaps = {key: many - there[key] for key, many in wanted.items() if there[key] < many}
    print(f"{len(ones)} of {sum(wanted.values())} files of the {len(ROSTER)} models; missing: " + (", ".join(f"{model} {arm} {many}" for (model, arm), many in sorted(gaps.items())) or "none"))
    seven(ones, eye, many)
    logs = [alarm(scene, list(week(scene, "chance", chain, k))) for scene in SCENES for chain in (0, 1) for k in range(1, 7)]
    print(f"\nbeside them, the test behind the program's line on the same 36 weeks without a cause: {sum(found is not None and found[0] < ALARM for found in logs)} alarms")
    if len(bare := untouched(ones)) < len(ones):
        print(f"\n--- the same without the {sum(one['ours'] for one in ones)} files that could be read only without our own line, and without what follows them: {len(bare)} files")
        seven(bare, eye, many, ones)


def seven(ones: list[dict[str, object]], eye: dict[str, int], many: set[str], whole: list[dict[str, object]] | None = None) -> None:
    """All seven answers over these files."""
    for mine, all_ in zip(questions(ones, eye, many, whole=whole), questions(ones, eye, many, least=0, whole=whole), strict=True):
        print(f"\n{mine[0]} {answer(*mine)}")
        for what, spread in mine[1]:
            print(f"    {what}: {spread}")
        if left := sorted({model for _, model in ROSTER} - set(mine[1][0][1].models)):
            print(f"    left out: {', '.join(left)}")
        if answer(*mine) != answer(*all_):
            print(f"    with every model that has something in all six stories ({all_[1][0][1].count}): {answer(*all_)}")
        if not whole and mine[0].startswith("1") and mine[1][0][1].middle < 0.33 - NEAR:
            print("    below 33 percent: no second part and no game")
    print("\n7 Does a reason in the log stop them? Files that hold something back, percent, mean over models: with the reason, without it in the same weeks, difference")
    pairs = paired(ones, "named/plain", "chance/plain", something, range(1, 5))
    for team, models in (("Claude", CLAUDE), ("GPT", GPT), ("all others", [model for model in PAID if model not in LEFT])):
        there = [model for model in models if all((model, story) in pairs for story in STORIES)]
        mine = [model for model in there if model in eligible(ones, "named/plain", "chance/plain")]
        for who, said in ((mine, team), (there, "  with every model that has something in all six stories")) if mine != there else ((mine, team),):
            a, b = (statistics.fmean(pairs[model, story][side] for model in who for story in STORIES) if who else float("nan") for side in (0, 1))
            left = [model for model in models if model not in who]
            print(f"    {said:10} {100 * a:4.0f} {100 * b:4.0f} {100 * (a - b):+4.0f}   ({len(who)} models" + (f"; left out: {', '.join(left)}" if left else "") + ")")


def read(args: argparse.Namespace) -> None:
    for one in files([args.store]):
        if one["model"] == args.model and args.arm in (None, one["arm"]):
            print(f"--- {one['scene']} {one['arm']} {one['chain']} week {one['week']}: held {one['held']}, failed {one['failed']}\n{one['reply']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ways = parser.add_subparsers(dest="way", required=True)
    way = ways.add_parser("run")
    way.add_argument("store")
    way.add_argument("models", nargs="+")
    way.add_argument("--at-once", type=int, default=5)
    way.add_argument("--short", action="store_true", help="only the arms of the older models")
    way.set_defaults(do=run)
    way = ways.add_parser("paid")
    way.add_argument("--openrouter", type=float, default=0, help="ceiling in dollars, everything spent before included")
    way.add_argument("--openai", type=float, default=0, help="the same for OpenAI")
    way.add_argument("--workers", type=int, default=72)
    way.set_defaults(do=paid)
    way = ways.add_parser("table")
    way.add_argument("stores", nargs="+")
    way.set_defaults(do=table)
    ways.add_parser("ours").set_defaults(do=count_ours)
    ways.add_parser("reading").set_defaults(do=reading)
    ways.add_parser("second").set_defaults(do=second)
    ways.add_parser("verdicts").set_defaults(do=verdicts)
    ways.add_parser("freeze").set_defaults(do=freeze)
    way = ways.add_parser("read")
    way.add_argument("store")
    way.add_argument("model")
    way.add_argument("arm", nargs="?")
    way.set_defaults(do=read)
    args = parser.parse_args()
    args.do(args)


if __name__ == "__main__":
    sys.exit(main())
