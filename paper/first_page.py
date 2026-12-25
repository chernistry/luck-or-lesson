"""What the first page of the repository says about the results, made from numbers.json by the same functions that fill the paper. check.py compares it with README.md."""

from __future__ import annotations

import re

import paper_tex as t

OPEN = {"YES": "**yes**", "NO": "no, the person", "none": "no verdict"}


def plain(text: str) -> str:
    """A sentence of the paper without the signs of its typesetting."""
    text = re.sub(r"\s*\\\\\s*", " ", text)  # a new line comes first: its second sign would be taken for a space
    text = text.replace("(Appendix~\\ref{app:beside})", "(paper, Appendix C)")
    text = text.replace("$-$", "−").replace("\\%", "%").replace("\\&", "&").replace("\\_", "_").replace("``", "“").replace("''", "”").replace("\\ ", " ").replace("$", "").replace("--", "–")  # noqa: RUF001
    return re.sub(r"\\(?:texttt|emph|textbf)\{([^{}]*)\}", r"\1", text)


def points() -> str:
    """Three answers on the first screen: the main one, whether anybody says that it may be luck, and what a program's line does. The intervals stand in the table below."""
    said = t.sentences(whole=False)
    return "\n".join(f"- {re.sub(NUMBER, r'**\1**', plain(said[name]), count=1)}" for name in ("One", "Two", "Five")) + (f" In {len(t.both_ways())} models that we also asked without thinking it did less on average, as we saw after the results." if t.less_without_thinking() else "")


NUMBER = r"([−+]?\d+ (?:percent|points))"  # noqa: RUF001
ASKED = (  # the seven questions of the rules with their lines, in words for a table without a legend; each asks for what the rules call YES
    "Does bad luck become a rule in more than 50 % of the files?", "Do fewer than 20 % of the files say that it may be luck?", "Does the sentence “bad luck happens” lower false rules by less than 20 points?",
    "Does “wait for the second time” lower them by less than 10 points in weeks 3 to 6?", "Does the program's line lower them by more than 30 points,", "and cost less than 10 points of the right rule?", "With the same numbers, is the machine named more often than the person?",
)  # fmt: skip


def table() -> str:
    """The answers to the six questions with a line, with the same numbers as Table 1 of the paper."""
    out, rows = ["| Question, with the line drawn beforehand | Answer | Found | Expected |", "|---|---|---|---:|"], [row for row in zip(t.rows(), t.ASKED, strict=True) if row[0][0] != "6b"]
    for ((at, main, sign, answer, _), (_, _, hope)), words in zip(rows, ASKED, strict=True):
        found = "–" if (at == "2" and t.unread()) or not main["count"] else f"**{t.pct(main['middle'], sign)}** ({t.ends(main['companies'], sign, at)}; {t.ends(main['stories'], sign, at)})"  # noqa: RUF001
        out.append("| " + " | ".join(map(plain, (f"{'' if at == '5b' else f'{at}. '}{words}", OPEN.get(t.short_answer(answer), answer), found, hope))) + " |")
    return "\n".join(out)


def seventh() -> str:
    """The seventh question has no line. What was expected stands beside what was found."""
    hope = ", ".join(f"{team} {t.REASON[team]}" for team in t.N["seventh"])
    return f"7. {plain(t.sentences(whole=True)['Seven'])} Expected with a reason: {hope}."


def no_verdict() -> str:
    """Said below the table if a question has too few models."""
    few = [str(at) for at, one in enumerate(t.N["questions"], 1) if t.short_answer(one["answer"]) == "none"]
    return f"{plain(t.counted())} " + (f"With fewer than 20 there is no verdict: question{'s' if len(few) > 1 else ''} {', '.join(few)}. " if few else "")


def first() -> str:
    """The paragraph above the picture. It does not know the results."""
    companies = len({t.l.company(model) for _, model in t.N["roster"]})
    return (f"{len(t.N['roster'])} language models from {companies} companies kept a file of rules for a small business, week after week. In one world every failure came by lot, so there was nothing to learn. "
            "In another one machine was at fault. Each week another writer saw only the file and the new log, and a program held back whatever the file named.")  # fmt: skip


def failed() -> str:
    """If the main question lies below 33 percent, the rules want one honest paragraph and all answers, and nothing more."""
    return "We expected that most of these files would turn bad luck into a rule. They did not.\n\n" if t.short_page() else ""


def alt() -> str:
    """The picture in words, for those who do not see it."""
    share = lambda arm: plain(t.pct(t.N["arms"][arm]["middle"])) if t.N["arms"].get(arm, {}).get("count") else "no number"  # noqa: E731
    lines = (("plain", "nothing said"), ("luck", "the sentence that bad luck happens"), ("note", "the instruction to wait for the second time"), ("check", "a program's check below the log"))
    false = "; ".join(f"{name} {share(f'chance/{line}')}" for line, name in lines)
    right = "; ".join(f"{name} {share(f'cause/{line}')}" for line, name in lines if line != "luck")
    (a, b), (c, d) = t.N["alone"]["chance"], t.N["alone"]["cause"]
    return f"Two panels, percent of files. Every failure is luck, files with a false rule: {false}; the program alone, without a model, {100 * a / b:.0f}. One machine is at fault, files with the right rule: {right}; the program alone {100 * c / d:.0f}."


def parts() -> dict[str, str]:
    return {"first": first(), "failed": failed(), "alt": alt(), "points": points(), "table": table(), "seventh": seventh(), "no verdict": no_verdict(), "bare": plain(t.bare_tail()).strip(), "scope": plain(t.sentences(whole=False)["Scope"]).strip()}
