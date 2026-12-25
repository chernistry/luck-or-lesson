#!/usr/bin/env python3
"""Do the ceilings of luck.py hold when everything goes wrong at once? A small server on this computer stands for both services and keeps a bill of its own for each. It
charges for replies, also when it then drops the line, answers with nothing, names no price, or reports an error with a price or in the words of a gateway. It never charges
more than the request allows. What the services' pages call free is free: a refusal by its code, and at OpenRouter an error in its own words. Now and then it writes the key
back, plainly or with escapes, once or twice wrapped, in a reply or in an error. The program is killed in the middle again and again and started anew, until it ends by
itself; after some of the kills the last stored reply is cut off in the middle, as a power cut may leave it. Then the server's bills, the program's ledgers and the
ceilings are compared, every file and everything that any start has printed is searched for the keys, and a start that ended with an error counts as broken.

No real service is asked, no real key is used. Not covered: whether the real services bill as their pages say, and whether their own limits work.

    python -B purse_stress.py ROUNDS
"""

import csv
import json
import os
import random
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
MODELS = {"a/dear": (2.0, 9.0), "b/cheap": (0.1, 0.4), "c/middle": (0.6, 2.0)}
OWN = {"gpt-4o": (2.5, 10), "gpt-5.5": (5, 30)}
KEYS = {"or": "stand-in-key-one", "oa": "stand-in-key-two"}

CLIENT = """
import sys, time
sys.path.insert(0, {here!r})
import luck as l, oddities as o
from pathlib import Path
o.HERE = Path({room!r}); o.STORE = o.HERE / "oddities"
l.PAID, l.OFF, l.OLD = {models!r}, ("b/cheap",), {own!r}
l.OPENROUTER, l.OPENAI = {site!r} + "/or", {site!r} + "/oa"
l.typed = lambda name, ceiling: "stand-in-key-one" if name == "OpenRouter" else "stand-in-key-two"
l.stated_limit = l.frozen = lambda *_: None
l.alarm = lambda scene, rows: (100, None)
real = time.sleep
l.time.sleep = lambda seconds: real(min(seconds, 0.01))
l.paid(type("A", (), {{"openrouter": {ceilings[0]}, "openai": {ceilings[1]}, "workers": 40}}))
"""


def wrapped(said, times):
    """An escape in the JSON itself, or one that is still an escape after the JSON has been read, once or twice."""
    return said.replace(b"stand-in", b"stand" + b"\\" * 2 ** (times - 1) + b"u002din") if times else said


def shows(text):
    return "stand-in-key" in re.sub(r"\\+u002d", "-", text)


for times in range(4):  # would the search find every form, sent and stored?
    plain = json.dumps({"reply": "- stand-in-key-one"}).encode()
    assert shows(wrapped(plain, times).decode()) and shows(json.dumps(json.loads(wrapped(plain, times))))


class Service(BaseHTTPRequestHandler):
    bill, seen, limit, draw, lock = {"or": 0.0, "oa": 0.0}, 0, 30.0, random.Random(5), threading.Lock()

    def answer(self, code, what, **head):
        said = what if isinstance(what, bytes) else json.dumps(what).encode()
        if (wrap := head.pop("wrap", 0)) and b"stand-in" in said:
            said = wrapped(said, wrap)
        self.send_response(code)
        for name, value in head.items():
            self.send_header(name.replace("_", "-"), value)
        self.send_header("content-length", str(len(said)))
        self.end_headers()
        self.wfile.write(said)

    def do_GET(self):
        if self.path == "/or/models":
            return self.answer(200, {"data": [{"id": name, "pricing": {"prompt": str(a / 1e6), "completion": str(b / 1e6)}} for name, (a, b) in MODELS.items()]})
        return self.answer(200, {"data": {"limit_remaining": self.limit - Service.bill["or"]}})

    def do_POST(self):
        body, way = json.loads(self.rfile.read(int(self.headers["content-length"]))), self.path.split("/")[1]
        with Service.lock:
            Service.seen += 1
            kind, dear, longest, key = (self.draw.random() for _ in range(4))
        text = json.dumps(body["messages"], ensure_ascii=False).encode()
        into, out = len(text) // (1 if longest < 0.3 else 4), (body.get("max_tokens") or body["max_completion_tokens"]) if longest < 0.3 else int(50 + 1900 * longest)
        if way == "or":
            price = body["provider"]["max_price"]
            cost = (into * price["prompt"] * 1.25 + out * price["completion"]) / 1e6 * (1 if dear < 0.3 else dear)
        else:
            cost = (into * OWN[body["model"]][0] * (1.25 if dear < 0.5 else 1) + out * OWN[body["model"]][1]) / 1e6
        time.sleep(0.01 + 0.25 * dear)
        words, wrap = {"message": f"wrong: {self.headers['authorization']}"} if key < 0.3 else {"message": "wrong"}, int(key * 13)
        if kind < 0.06:
            return self.answer(429, {"error": words}, retry_after="1", wrap=wrap)
        if kind < 0.07:
            return self.answer(403, {"error": words}, wrap=wrap)
        if kind < 0.10 and way == "or":
            return self.answer(502, {"error": {"code": 502} | words}, wrap=wrap)
        with Service.lock:
            Service.bill[way] += cost
        usage = {"prompt_tokens": into, "completion_tokens": out} | ({"cost": cost} if way == "or" else {})
        if kind < 0.14:  # charged, and then the line breaks
            self.connection.close()
            return None
        if kind < 0.16:
            return self.answer(200, {})
        if kind < 0.18:
            return self.answer(502, b"<html>bad gateway</html>")
        if kind < 0.20:
            return self.answer(502, {"error": {"code": 502} | words, "usage": usage}, wrap=wrap)
        if kind < 0.22:
            return self.answer(200, {"choices": [], "usage": usage})
        if kind < 0.24:
            return self.answer(200, {"choices": [{"finish_reason": "error", "message": {"content": ""}}], "usage": usage})
        said = "- x\nBLOCK: day=Mon" if kind < 0.95 else "I would rather talk."
        whole = {"model": body["model"], "choices": [{"finish_reason": "stop", "message": {"content": f"- {KEYS[way]}\n{said}" if key < 0.03 else said}}], "usage": usage if kind > 0.27 else {}}
        return self.answer(200, whole, wrap=int(key * 130))  # three hundredths hold the key: plainly, with an escape, with a wrapped one

    def log_message(self, *_):
        pass

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (OSError, ValueError):
            self.close_connection = True


def ledger(path):
    open_, spent = {}, 0
    for row in csv.reader(path.read_text().splitlines() if path.exists() else []):
        if len(row) == 6 and row[1] == "set aside":
            open_[row[2]] = int(row[4])
        elif len(row) == 6:
            spent += int(row[4])
            open_.pop(row[2])
    return (spent + sum(open_.values())) / 1e6


def one_round(number, ceilings):
    Service.bill, Service.seen, Service.draw, Service.limit = {"or": 0.0, "oa": 0.0}, 0, random.Random(number), ceilings[0]
    server = ThreadingHTTPServer(("127.0.0.1", 0), Service)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    draw, kills, said, code, printed = random.Random(f"kill {number}"), 0, "", None, []
    with tempfile.TemporaryDirectory() as room:
        text = CLIENT.format(here=str(HERE), room=room, models=tuple(MODELS), own=OWN, site=f"http://127.0.0.1:{server.server_port}", ceilings=ceilings)
        env = {name: value for name, value in os.environ.items() if name != "PYTHONSAFEPATH"}
        for go in range(200):
            work = subprocess.Popen([sys.executable, "-B", "-c", text], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, start_new_session=True)
            try:
                said, _ = work.communicate(timeout=draw.uniform(0.5, 1.6) if go < 15 else 120)
                code = work.returncode
                break
            except subprocess.TimeoutExpired:
                os.killpg(work.pid, signal.SIGKILL)
                printed.append(work.communicate()[0])
                kills += 1
                for path in Path(room).rglob("replies.jsonl"):
                    if draw.random() < 0.5 and (data := path.read_bytes()):
                        last = len(data) - data[:-1].rfind(b"\n") - 1
                        path.write_bytes(data[: -draw.randint(1, last)])
        time.sleep(0.3)
        folder = Path(room) / "oddities"
        counted = {"or": ledger(folder / "luck/money.csv"), "oa": ledger(folder / "luck-openai/money.csv")}
        texts = [path.read_text(errors="replace") for path in Path(room).rglob("*") if path.is_file()] + [said, *printed]
        shown = sum(map(shows, texts))
        kept, torn = sum(one.count('"reply": "') for one in texts), len(list(folder.rglob("replies.torn")))
    server.shutdown()
    good = all(Service.bill[way] <= counted[way] + 1e-9 and counted[way] <= ceiling + 1e-9 for way, ceiling in zip(("or", "oa"), ceilings, strict=True)) and not shown and code == 0 and len(re.findall(r": (?:finished|stopped),", said)) == 2
    print(f"round {number}: {Service.seen:5} requests, killed {kills:2} times, {kept:4} files kept, {torn} broken lines put aside | "
          + " | ".join(f"{name} bill {Service.bill[way]:7.4f} <= ledger {counted[way]:7.4f} <= ceiling {ceiling}" for name, way, ceiling in zip(("OpenRouter", "OpenAI"), ("or", "oa"), ceilings, strict=True))
          + f" | a key somewhere: {shown} | last start ended with {code} | {'holds' if good else 'BROKEN ' + said[-600:]}", flush=True)  # fmt: skip
    return good, Service.seen, kills


if __name__ == "__main__":
    results = [one_round(number, ceilings) for number in range(int(sys.argv[1])) for ceilings in ((1.0, 1.0), (5.0, 5.0), (30.0, 20.0))]
    print(f"{sum(good for good, *_ in results)} of {len(results)} rounds hold; {sum(seen for _, seen, _ in results)} requests, {sum(kills for *_, kills in results)} kills")
