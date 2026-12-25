#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["certifi"]
# ///
"""GPT's missing part of the counted run, through OpenAI's own service: the third version. LUCK-THIRD.md says what is different and why.

    uv run luck_third.py run       one window and one key, typed once, not shown and not stored: asks the three models that answer the questions, writes the list for the
                                   readers of question 2, waits until the first of them has read it, asks the second one, and at last what stands beside the questions
    uv run luck_third.py status    how many files are there and what they have cost. No key, nothing is asked
    uv run luck_third.py missing "why"    writes down that what is still open in the first part was refused for good, so that the readers can begin. Nothing is asked
    uv run luck_third.py freeze    writes the digests of this version's files. Without them, or if one of them has changed, nobody is asked

luck.py stays as it was frozen. This file starts its functions with other models, the prices of OpenAI and new ceilings. It writes no request, reads no last line and works
out no result by itself. Two things that its outside reader found in the paid way of luck.py are mended here, from outside: how often a file may be asked for again is counted
for each file and not for each wording, and a ledger that cannot be written ends everything.
"""

from __future__ import annotations

import csv
import fcntl
import getpass
import hashlib
import json
import os
import re
import shutil
import ssl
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

import luck as l

HERE = Path(__file__).resolve().parent
NEWER = {  # dollars for a million tokens in and out at the standard tier, looked up on 25 December 2026. The lower price of gpt-5.6-sol was a promotion that has ended
    "gpt-6-luna": (0.1, 0.5), "gpt-6.2-sol": (2, 10), "gpt-6.3-astra": (8, 40), "gpt-5.6-sol": (5, 30), "gpt-6-sol": (2, 10),
}  # fmt: skip
BEFORE = "luck-openai", 144072, "6d5249d245ecf122dac81b0465c8e736f391dd3b216b8851800478c68683db88", 19_596_657  # the ledger that the first version left: bytes, their SHA-256, millionths of a dollar
THROUGH = {  # the two parts that are through, and the SHA-256 of their replies: the list for the readers is drawn from them, too
    "luck": "8d60f5263fe273bc516db7d47da0015b922ccc97efb88c4dbbdf8b445e151c0b",
    "luck-claude": "6bff44183da5f531d0d542524a1de7ef637e2eec2d59d1d292cf21f5c9f04e64",
}
TOTAL, KEPT = 49.4, 8.0  # dollars: all new money of this version together, and what the first part has to leave for the second reader
PARTS = (  # store, models, only four of the eight arms, in the order in which they are paid for
    ("luck-gpt", l.GPT, False),  # the three that answer the questions
    ("luck-gpt-line", ("gpt-5.6-sol", "gpt-6-sol"), True),  # beside the questions
    ("luck-openai", tuple(l.OLD), True),  # beside the questions; the first version's ceiling left 99 files open
)
READER = "luck-reader"  # the second reader of question 2, who is asked between the first part and the two others
LEDGERS = (*(part[0] for part in PARTS), READER)
FLIGHT, WORKERS = 10.0, 16  # dollars: the highest prices of all requests under way together; and how many chains go on side by side
BEHIND = 3  # the exit code if only something beside the questions is missing
FILES = ("LUCK-THIRD.md", "luck_third.py", "test_luck_third.py", "luck-third.command", "luck-frozen.txt")  # the last one holds the digests of the ten files of the second version
FROZEN = HERE / "luck-third-frozen.txt"
MISSING = HERE / "luck-third-missing.txt"  # only if something of the first part was refused for good: when, why, and which places
REFUSED = re.compile(r"Final: (?:400|403|404|413|422)\b(?! the reply held)")  # errors that do not pass by themselves. A reply that luck.py threw away because the key stood in it has the number 400, too
CHAIN, NOW = l.one_chain, threading.local()  # the frozen function, and which chain a worker is at


def digests() -> str:
    return "".join(f"{hashlib.sha256((HERE / name).read_bytes()).hexdigest()}  {name}\n" for name in FILES)


def frozen() -> None:
    """Nobody is asked before the files of both versions are frozen, after one of them has changed, or while a file named luck-stop lies here."""
    l.frozen()
    if not FROZEN.exists() or FROZEN.read_text(encoding="utf-8") != digests():
        raise SystemExit("The third version is not frozen, or a file has changed since. Nobody is asked.")


def spent(store: str) -> float:
    """What the ledger of a store says, in dollars. A request without a settlement counts with its highest price."""
    path, open_ = HERE / "oddities" / store / "money.csv", {}
    settled = 0
    for row in csv.reader(path.read_text(encoding="utf-8").splitlines()) if path.exists() else ():
        if len(row) == 6 and row[1] == "set aside":
            open_[row[2]] = int(row[4])
        elif len(row) == 6 and row[1] == "settled":
            settled += int(row[4])
            open_.pop(row[2], None)
    return (settled + sum(open_.values())) / 1e6


def new_money() -> float:
    return sum(map(spent, LEDGERS)) - BEFORE[3] / 1e6


def ceiling_of(store: str) -> float:
    """What this ledger may hold in all: what it holds already and all that is left of TOTAL. The first part leaves the second reader what he still needs of KEPT. The parts go on
    one after the other, and a request without a settlement counts in full, so all ledgers together never take more new money than TOTAL."""
    kept = max(0.0, KEPT - spent(READER)) if store == PARTS[0][0] else 0.0
    return max(1e-6, round(spent(store) + TOTAL - new_money() - kept, 6))  # with nothing left the purse closes at its first request


def as_left() -> None:
    """What earlier runs left has to be there to the byte, or the ceilings would let more money through than LUCK-THIRD.md says, and the readers' list would be another one. A
    ledger that knows of less money than its replies have cost, or that holds a price dearer than the highest one, stops everything before a key is typed."""
    store, many, value, _ = BEFORE
    path = HERE / "oddities" / store / "money.csv"
    if hashlib.sha256((path.read_bytes() if path.exists() else b"")[:many]).hexdigest() != value:
        raise SystemExit(f"The ledger of {store} does not begin with what the first version wrote. Nobody is asked.")
    for store, value in THROUGH.items():
        path = HERE / "oddities" / store / "replies.jsonl"
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != value:
            raise SystemExit(f"The replies of {store} are not those of the day when that part was through. Nobody is asked.")
    for store in LEDGERS:
        cost = sum(row.get("dollars") or 0 for row in l.lines(HERE / "oddities" / store / "replies.jsonl"))
        if spent(store) < cost - 1e-6:
            raise SystemExit(f"{store}: the replies have cost {cost:.2f} dollars, and the ledger knows of {spent(store):.2f}. Nobody is asked.")
        purse = purse_for(store, l.AUTHORIZED["OpenAI"], "")  # only to see what its ledger says
        purse.lines.close()
        if purse.closed:
            raise SystemExit(f"{purse.closed} Nobody is asked.")
    if new_money() > TOTAL + 1e-6:
        raise SystemExit(f"The ledgers hold {new_money():.2f} dollars of new money, more than {TOTAL:.2f}. Nobody is asked.")


def status() -> None:
    for store, models, short in PARTS:
        there = Counter(model for (model, _), row in l.stored(store).items() if row.get("reply") is not None)
        each = Counter(model for model, _, arm, _ in l.chains(list(models), short=short) for _ in range(l.PLAN[arm][1]))
        print(f"{store}: {spent(store):.2f} dollars; " + ", ".join(f"{model} {there[model]} of {each[model]}" for model in models))
    print(f"{READER}: {spent(READER):.2f} dollars. New money in all: {new_money():.2f} of {TOTAL:.2f} dollars")


# --- the key ------------------------------------------------------------------------------------------------


def typed() -> str:
    """Only what is typed here counts, so that no key which lies in the surroundings for other work is charged. What is plainly no key is asked for again, without showing it."""
    if not sys.stdin.isatty():
        raise SystemExit("The key is typed into a Terminal window. Nothing was sent.")
    while True:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            said = getpass.getpass("OpenAI key (nothing will show; an empty line stops): ").strip()
        if not said:
            raise SystemExit("No key. Nothing was sent.")
        if re.fullmatch(r"sk-[A-Za-z0-9_-]{20,}", said):
            return said
        print("That is no key of OpenAI: it begins with sk- and has no spaces. Once more, please.")


def models_of(key: str) -> set[str] | None:
    """The models that this key may ask. The list costs nothing. None if the key is not known; an empty set if it may not read the list: then the first request tells."""
    frozen()  # a stop may have been laid down while the key was typed
    import certifi  # noqa: PLC0415 - only for direct calls

    door = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())), l.NoWayOn)
    try:
        with door.open(urllib.request.Request(f"{l.OPENAI}/models", headers={"authorization": f"Bearer {key}"}), timeout=60) as answer:
            return {model["id"] for model in json.loads(answer.read())["data"]}
    except urllib.error.HTTPError as error:
        if error.code == 401:
            return None
        if error.code == 403:
            return set()
        raise SystemExit(f"OpenAI answers with the error {error.code}. No model was asked.") from None
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"OpenAI cannot be reached ({type(error).__name__}). No model was asked.") from None


def good_key() -> str:
    while (there := models_of(key := typed())) is None:
        print("OpenAI does not know this key. Once more, please, or an empty line to stop.")
    if there and (gone := sorted({*l.GPT, l.SECOND} - there)):  # not for the others: what stands beside the questions does not hold them up
        raise SystemExit(f"This key may not ask {', '.join(gone)}. No model was asked.")
    return key


# --- asking -------------------------------------------------------------------------------------------------


class Tries(defaultdict):
    """How often a file was asked for again in this start. luck.py counts by the words of the request, and two files of different stories can have the same words, for example
    when everything is held back. Here every chain counts for itself; inside a chain no two weeks have the same words."""

    def __getitem__(self, words: bytes) -> Counter:
        return super().__getitem__((getattr(NOW, "chain", None), words))


def one_chain(book: l.Notebook, model: str, scene: str, arm: str, chain: int, *more: object) -> bool:
    """The frozen function, which now also says whose tries are counted."""
    NOW.chain = model, scene, arm, chain
    return CHAIN(book, model, scene, arm, chain, *more)


def purse_for(store: str, ceiling: float, key: str) -> l.Purse:
    folder = HERE / "oddities" / store
    folder.mkdir(parents=True, exist_ok=True)
    purse = l.Purse("OpenAI", l.OPENAI, key, ceiling, l.OLD | NEWER, folder / "money.csv")
    purse.tries, write = Tries(Counter), purse.write

    def surely(*row: object) -> None:
        """A ledger that cannot be written ends everything. luck.py alone would take it for an error of the model and go on, with others waiting for money that never comes back."""
        try:
            write(*row)
        except (OSError, ValueError) as why:
            l.STOP.set()
            purse.close(f"The ledger of {store} cannot be written ({type(why).__name__}).")
            raise

    purse.write = surely
    return purse


def part(store: str, models: tuple[str, ...], short: bool, key: str) -> bool:
    """Asks for what is missing in one store, up to three starts one after the other, as the rules want it: until nothing more comes. Returns whether every chain is through.
    If the purse closes, everything ends here, for whatever reason and even if no file is missing: at the ceiling, without credit, with a key that is refused, at a price that
    was not reckoned with. A person looks before anything more is paid for."""
    for _ in range(3):
        frozen()
        book, purse = l.notebook(store), purse_for(store, ceiling_of(store), key)
        l.one_chain = one_chain
        try:
            with ThreadPoolExecutor(1) as pool:  # so that Ctrl+C reaches this thread and not a worker
                work = pool.submit(l.fill, book, f"OpenAI, {store}", l.chains(list(models), short=short), l.openai(purse), WORKERS, purse)
                try:
                    open_ = work.result()
                except KeyboardInterrupt:
                    l.o.say("Stopped by hand: nothing new goes out, a few minutes for the replies under way")
                    l.STOP.set()
                    purse.close("Stopped by hand.")
                    work.result()
                    raise SystemExit("Start this window again: what is there is not asked for again.") from None
        finally:
            l.one_chain = CHAIN
            purse.lines.close()
            l.release()
        if purse.closed:
            raise SystemExit(f"{purse.closed} Nothing more is asked. A person has to look first.")
        if not open_:
            return True
    return False


def still_open() -> list[str]:
    """The places of the first part at which a chain stands still: no reply there, and fewer than three that could not be read."""
    store, models, short = PARTS[0]
    rows, out = l.stored(store), []
    for model, scene, arm, chain in l.chains(list(models), short=short):
        for k in range(1, l.PLAN[arm][1] + 1):
            row = rows.get((model, place := f"{scene} {arm} {chain} {k}")) or {}
            if row.get("reply") is None:
                out += [f"{model} {place}"] if row.get("unreadable", 0) < 3 else []
                break
    return sorted(out)


def may_still_come(open_: list[str]) -> list[str]:
    """Those of these places that were not refused in each of their last three starts by an error that does not pass."""
    last = defaultdict(list)  # what came of each place, in the order in which it came
    for row in l.lines(HERE / "oddities" / PARTS[0][0] / "replies.jsonl"):
        last[f"{row['model']} {row['place']}"].append(bool(REFUSED.match(str(row.get("error")))))
    return [place for place in open_ if last[place][-3:] != [True] * 3]


def missing(why: str) -> None:
    """The rules go on "until nothing more comes". A request that OpenAI refuses for good would stay open for ever. If each open place has been refused in three starts, by an error
    that does not pass, a person may write that down with a reason, and the readers begin without these files. Nothing else counts as the end: no stop, no busy service, no empty purse."""
    frozen()
    if not (open_ := still_open()):
        raise SystemExit("Nothing is missing.")
    if may := may_still_come(open_):
        raise SystemExit(f"Something may still come, so this is not the end: {'; '.join(may)}")
    MISSING.write_text(f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ} {' '.join(why.split())}\n" + "".join(f"{place}\n" for place in open_), encoding="utf-8")
    print(MISSING.read_text(encoding="utf-8"), end="")


def given_up() -> bool:
    """Is it written down that all that is open now was refused for good? The refusals have to be there still: a note that has outlived them stops everything."""
    if not MISSING.exists() or not (open_ := still_open()) or MISSING.read_text(encoding="utf-8").splitlines()[1:] != open_:
        return False
    if may := may_still_come(open_):
        raise SystemExit(f"{MISSING.name} says that these places were refused for good, and the replies do not bear it out: {'; '.join(may)}. A person has to look.")
    return True


def first_reader() -> None:
    """Waits until every file of the list has a verdict of the first reader, who knows nothing of the second. What cannot be right in his file is told, once each time that it changes."""
    texts, told = set(l.listed()), ""
    l.o.say(f"The first reader has {len(texts)} files to read. This window waits and then goes on by itself")
    while True:
        frozen()
        try:
            there = set(l.votes(l.EYES[0]))
            if there == texts:
                return
            wrong = f"{l.EYES[0].name}: {len(there - texts)} verdicts belong to no file of the list" if there - texts else ""
        except SystemExit as why:
            wrong = str(why)
        if wrong and wrong != told:
            l.o.say(wrong)
        told = wrong
        time.sleep(5)


def second_reader(key: str) -> bool:
    """The frozen function asks, and only the way to the model is another one."""
    purse, plan = purse_for(READER, ceiling_of(READER), key), l.o.tool
    ask = l.openai(purse)
    l.o.tool = lambda _: lambda model, text, *_: ask(model, text)
    try:
        for _ in range(3):
            l.second(None)
            if purse.closed:
                raise SystemExit(f"{purse.closed} Nothing more is asked. A person has to look first.")
            if set(l.votes(l.EYES[1])) == set(l.listed()):
                return True
        return False
    except l.o.Over as why:
        l.o.say(f"The second reader stopped: {why}")
        return False
    finally:
        l.o.tool = plan
        purse.lines.close()


def round_holds() -> None:
    """If more than 2 of the files without a word for chance name it all the same, the rules want more words and a second round of reading. The frozen program judges that. Then
    everything ends here, and what is left of the money is there for that round and not for what stands beside the questions. Nothing else that it works out is shown or kept."""
    if why := l.named_chance(l.main_files(), l.eyes(), set(l.listed()))[1]:
        raise SystemExit(f"This round of reading does not count: {why}. Nothing more is asked, so that the money is there for another round. A person has to look.")


def run() -> None:
    """One window at a time. Each ledger has a lock of its own, but what is left of TOTAL is reckoned over all four: two windows at two parts could both count on the same money."""
    frozen()
    (HERE / "oddities").mkdir(exist_ok=True)
    with (HERE / "oddities" / "luck-third.lock").open("a", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise SystemExit("Another window is at this already. Nothing was sent.") from None
        everything()


def everything() -> None:
    for name in l.METERED:
        os.environ.pop(name, None)
    l.AUTHORIZED = l.AUTHORIZED | {"OpenAI": round(TOTAL + BEFORE[3] / 1e6, 6)}  # the most that one ledger can hold: that of the first version, with all new money
    l.FLIGHT = l.FLIGHT | {"OpenAI": FLIGHT}
    as_left()
    key = good_key()
    if awake := shutil.which("caffeinate"):
        l.o.subprocess.Popen([awake, "-i", "-w", str(os.getpid())])  # noqa: S603
    try:
        if not given_up() and not part(*PARTS[0], key):
            raise SystemExit(f"{len(still_open())} chains of the part that answers the questions stand still. Nothing is read. Start this window again: what is there is not asked for again.")
        if not l.LIST.exists():
            l.reading(None)
        elif not l.up_to_date(set(l.listed()), l.main_files()):
            raise SystemExit(f"{l.LIST.name} is not the list that these files give. A person has to look.")
        first_reader()
        if not second_reader(key):
            raise SystemExit("The second reader is not through. Start this window again: what is there is not asked for again.")
        round_holds()
        l.o.say("Both readers are through. What answers the questions is there. Now what stands beside them")
        behind = [one[0] for one in PARTS[1:] if not part(*one, key)]
    finally:
        l.STOP.clear()
        l.release()
    status()
    if behind:
        l.o.say(f"Beside the questions something is still missing: {', '.join(behind)}. Started again, this window asks for it")
        raise SystemExit(BEHIND)


if __name__ == "__main__":
    os.chdir(HERE)
    if len(sys.argv) == 3 and sys.argv[1] == "missing" and sys.argv[2].strip():
        missing(sys.argv[2])
    elif sys.argv[1:] == ["freeze"]:
        FROZEN.write_text(digests(), encoding="utf-8")
        print(FROZEN.read_text(encoding="utf-8"), end="")
    elif sys.argv[1:] in (["run"], ["status"]):
        {"run": run, "status": status}[sys.argv[1]]()
    else:
        print(__doc__)
