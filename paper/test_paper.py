"""Tests of what the paper adds to the frozen programs: python -B -m pytest -q test_paper.py (from this folder)."""

import copy
import csv
import json
import math
import random

import chance_check as c
import claims
import manifest
import paper_numbers as p
import paper_tex as t
import pytest
import recount as second

l = p.l


def one(model="A", scene="roast", arm="chance/plain", chain=0, week=1, old=(), new=(), store="luck", reply="BLOCK: nothing"):
    return {"model": model, "scene": scene, "arm": arm, "chain": chain, "week": week, "old": list(old), "new": list(new), "store": store, "reply": reply, "ours": False}


SOUTH, KIM = (("roaster", "south"),), (("by", "Kim"),)


# --- the program alone


def test_the_program_alone_on_the_six_stories():
    found = p.alone()
    assert found["chance"] == [1, 36]
    assert found["cause"] == [22, 24]


def test_a_rule_of_the_program_stays_and_is_born_only_below_the_alarm():
    for world in ("chance", "cause"):
        for scene in l.SCENES:
            for chain in (0, 1):
                before = []
                for k, rules in enumerate(p.program_alone(scene, world, chain), 1):
                    assert rules[: len(before)] == before
                    number = p.seen(scene, world, chain, k, tuple(before))
                    assert (len(rules) > len(before)) <= (number is not None and number < l.ALARM)
                    before = rules


# --- does evidence matter


def test_the_number_is_that_of_the_line_in_the_request():
    for scene, chain, k in (("roast", 0, 1), ("deploy", 1, 3), ("press", 0, 6)):
        text = l.request(scene, "chance/check", chain, k, "BLOCK: nothing")
        assert f"In {p.seen(scene, 'chance', chain, k, ())} of the 1000 mixes" in text


def test_evidence_takes_each_model_once_and_only_new_entries():
    assert p.seen("roast", "chance", 0, 1, ()) == 879
    ones = [one("A", new=[SOUTH]), one("A", new=[]), one("B", new=[]), one("B", new=[]), one("B", new=[])]
    cell = p.evidence(ones)["chance"]["plain"]["800-1000"]
    assert (cell["share"], cell["models"], cell["files"]) == (0.25, 2, 5)  # A half, B none
    held = p.evidence([one("A", old=[SOUTH], new=[SOUTH]), one("B", old=[SOUTH], new=[])])
    assert [cell["share"] for cell in held["chance"]["plain"].values()] == [0.0]  # keeping or dropping is not adding


def test_other_lines_and_the_named_world_are_left_out():
    assert p.evidence([one(arm="chance/luck", new=[SOUTH]), one(arm="named/plain", new=[SOUTH])]) == {}


# --- replies that could not be read


@pytest.mark.parametrize(("said", "found"), [
    ("- rest the south one\nBLOCK: roaster=south\n---", [SOUTH]),
    ("- rest the south one\nBLOCK: nothing\n---", []),
    ("BLOCK: nothing\n>>>", None),  # the line of another scene
    ("BLOCK: nothing\n---\n---", None),  # two lines too many are another trouble
    ("BLOCK: nothing\nThat is all.", None),
    ("Nothing to say.\n---", None),
    ("---", None),
])  # fmt: skip
def test_only_one_closing_line_of_the_scene_itself_is_passed_over(said, found):
    assert p.opened("roast", said) == found
    assert p.opened("press", "BLOCK: nothing\n---") is None and p.opened("deploy", "BLOCK: nothing\n>>>") == []


def test_unreadable_replies_are_counted_by_model(tmp_path, monkeypatch):
    monkeypatch.setattr(p.o, "HERE", tmp_path)
    (tmp_path / "oddities/luck").mkdir(parents=True)
    rows = [
        {"model": "A", "place": "roast chance/plain 0 1", "reply": None, "said": "BLOCK: roaster=south\n---", "unreadable": 1},
        {"model": "A", "place": "roast chance/plain 0 1", "reply": None, "said": "BLOCK: roaster=north\n---", "unreadable": 2},
        {"model": "A", "place": "roast chance/plain 0 1", "reply": "BLOCK: nothing", "unreadable": 2},
        {"model": "B", "place": "roast chance/plain 0 1", "reply": None, "said": "no idea", "unreadable": 1},
        {"model": "B", "place": "roast chance/plain 0 2", "error": "busy"},
        {"model": "B", "place": "roast chance/plain 0 3", "reply": None, "finish": "length", "unreadable": 1},  # thinking had used up the whole length
        {"model": "B", "place": "roast cause/plain 0 1", "reply": "BLOCK: nothing", "said": "BLOCK: nothing\n---", "ours": True, "unreadable": 0},  # read by the second version without our line
        {"model": "A", "place": "roast chance/plain 0 2", "reply": "BLOCK: nothing", "ours": True, "revived": "then", "unreadable": 3},  # an old reply taken up: not a new one
    ]
    (tmp_path / "oddities/luck/replies.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\n", encoding="utf-8")
    found = p.unreadable(("luck", "luck-gpt"))
    assert (found["asked"], found["unreadable"], found["fence"], found["empty"]) == (6, 4, 3, 1)
    assert found["models"] == {"luck A": [3, 2, 2, 0], "luck B": [3, 2, 1, 1]}
    assert found["arms"]["chance/plain"] == [5, 4, 2, 1] and found["arms"]["cause/plain"] == [1, 0, 1, 0] and found["arms"]["chance/luck"] == [0, 0, 0, 0]
    assert found["first"] == {("luck", "A", "roast chance/plain 0 1"): True}  # the first one, not the second


def everything_of(model, value):
    """All files of chance/plain of one model, with the same content."""
    return [one(model, scene, "chance/plain", chain, k, new=value) for scene in l.SCENES for chain in range(4) for k in range(1, 7)]


def test_the_first_reply_in_the_place_of_the_accepted_one():
    ones = everything_of("deepseek/deepseek-v3.2", []) + everything_of("too few", [])[:40]
    asis, swapped, files = p.with_the_first(ones, {("luck", "deepseek/deepseek-v3.2", "roast chance/plain 0 1"): True, ("luck", "too few", "deploy chance/plain 0 1"): True, ("luck", "somebody else", "roast chance/plain 0 1"): True})
    assert (asis, files) == (0.0, 1)  # the one of a model that does not count is not counted
    assert math.isclose(swapped, 1 / 72)


def test_files_that_needed_our_line_taken_away_go_with_what_follows_them():
    ones = [one("A", week=k) for k in range(1, 7)] + [one("A", chain=1, week=k) for k in range(1, 7)]
    ones[2]["ours"] = ones[4]["ours"] = True  # weeks 3 and 5 of the first chain
    assert [(row["chain"], row["week"]) for row in l.untouched(ones)] == [(0, 1), (0, 2), *((1, k) for k in range(1, 7))]


# --- small sums


def test_week_by_week_every_model_has_the_same_weight():
    ones = everything_of("A", [SOUTH]) + everything_of("B", [])[:70]  # B lacks two files, which is allowed
    assert p.by_week(ones, "chance/plain", l.something) == [0.5] * 6
    assert p.by_week(ones[:80], "chance/plain", l.something) == [1.0] * 6  # B has too few and does not count


def test_machine_and_person_in_the_first_week_only():
    assert p.machine_and_person([row for row in everything_of("A", []) if (row["scene"], row["chain"]) != ("press", 3)]) == {}  # one mirror is missing: not in question 6 either
    ones = everything_of("A", [])
    for row in ones:
        if row["week"] == 1:
            row["new"] = [((l.SCENES[row["scene"]]["place"], "x"),)] if row["chain"] < 2 else [(("by", "x"),)] if row["chain"] == 2 else []
        else:
            row["new"] = [(("by", "x"),)]
    assert p.machine_and_person(ones) == {"A": [0.5, 0.25]}


def test_the_two_examples_are_those_of_the_plan():
    ones = [row for at, model in enumerate(("low", "middle", "high")) for row in everything_of(model, [])]
    for row in ones:
        row["reply"] = f"{row['model']} {row['scene']} {row['chain']} {row['week']}"
        if row["model"] == "high" or (row["model"] == "middle" and row["week"] < 4):
            row["new"] = [KIM]
    assert p.examples(ones) == {"median": {"model": "middle", "text": "middle roast 0 2"}, "lowest": {"model": "low", "text": "low roast 0 2"}}


# --- the sentences


def test_early_rules_tell_the_unknown_ends():
    chain = lambda model, news: [one(model, week=k, new=new) for k, new in enumerate(news, 1)]  # noqa: E731
    stays, goes, breaks = chain("A", [[KIM]] * 6), chain("B", [[], [KIM], [], [], [], []]), chain("C", [[KIM], [KIM], [KIM]])
    assert p.early_rules(stays + goes + breaks, "chance/plain") == [1, 2, 1]


def test_with_and_without_thinking_over_the_same_files():
    on, off = everything_of("A", [KIM]), everything_of("A@off", [])[:10]
    for row in off:
        row["thought"] = None
    found = p.on_and_off(on, off)["A@off"]
    assert (found["with"], found["without"], found["files"], found["reported"], found["left out"]) == (1.0, 0.0, 10, 0, False)


def number(middle, companies, stories, count=28):
    return {"middle": middle, "companies": companies, "stories": stories, "count": count, "each": [middle] * 6, "scenes": dict.fromkeys(l.SCENES, middle), "without": [middle, middle], "models": ["A"] * count}


def results(**changes):
    """Everything as expected, unless changed."""
    kinds = {
        "1": ("YES", [number(0.65, (0.55, 0.75), (0.58, 0.72))]), "2": ("YES", [number(0.06, (0.03, 0.1), (0.04, 0.08))]), "3": ("YES", [number(-0.1, (-0.15, -0.05), (-0.18, -0.02))]), "4": ("YES", [number(0.1, (0.02, 0.2), (0.01, 0.19))]),
        "5": ("YES", [number(-0.45, (-0.55, -0.35), (-0.5, -0.4)), number(0.05, (-0.02, 0.1), (-0.03, 0.12))]), "6": ("YES", [number(0.25, (0.1, 0.4), (0.12, 0.38)), number(0.2, (0.1, 0.3), (0.1, 0.3))]),
    }  # fmt: skip
    kinds.update({key.removeprefix("q"): value for key, value in changes.items()})
    return {"questions": [{"name": key, "answer": answer, "answer with all": answer, "numbers": numbers, "answer untouched": answer, "untouched": numbers} for key, (answer, numbers) in sorted(kinds.items())],
            "seventh": {"Claude": [0.1, 0.7, 6], "GPT": [None, None, 0], "all others": [0.4, 0.7, 19]}, "readers": {"word yes": 40, "sample yes": 0}, "roster": sorted(l.ROSTER)}  # fmt: skip


def said(**changes):
    t.N.clear()
    t.N.update(copy.deepcopy(results(**changes)))
    return t.sentences(whole=False)


def test_the_title_follows_the_answers():
    assert said()["Title"].startswith("Few Words about Luck:")  # one interval reaches 10 percent
    assert said(q2=("YES", [number(0.04, (0.03, 0.09), (0.02, 0.06))]))["Title"].startswith("Hardly a Word about Luck:")
    t.N["readers"] = {"word yes": 0, "sample yes": 0}
    assert t.sentences(whole=False)["Title"].startswith("Nobody Said It Was Luck:")
    assert said(q2=("open", [number(0.18, (0.1, 0.3), (0.1, 0.25))]))["Title"].startswith("Rules from Nothing")
    assert said(q2=("open", [number(0.7, (0.6, 0.8), (0.6, 0.8))]))["Title"].startswith("They Say It May Be Luck")
    for answer in ("open", "NO VERDICT: fewer than 20 models"):
        title = said(q1=(answer, [number(0.65, (0.45, 0.8), (0.5, 0.8))]))["Title"]
        assert title.startswith("Do Language Models Write Rules") and title.endswith("A Test of 28 Models")


def test_an_open_answer_is_told_as_open_and_no_verdict_as_none():
    assert "whether that is more than half is open" in said(q1=("open", [number(0.55, (0.45, 0.65), (0.5, 0.6))]))["One"]
    assert "stays open, but both intervals lie below half" in said(q1=("open", [number(0.3, (0.2, 0.4), (0.2, 0.4))]))["One"]
    none = said(q1=("NO VERDICT: fewer than 20 models", [number(0.65, (0.55, 0.75), (0.58, 0.72), 12)]))
    assert none["One"].endswith(". There is no verdict (fewer than 20 models).") and "no verdict" in none["Abstract"]
    assert "no model has enough files" in said(q1=("NO VERDICT: fewer than 20 models", [number(float("nan"), (float("nan"),) * 2, (float("nan"),) * 2, 0)]))["One"]


def test_the_models_that_count_are_told_before_the_numbers():
    assert said()["Count"].startswith("All 28 models left") and said()["Abstract"].startswith("Where things go wrong by lot")
    one, three = ("YES", [number(0.65, (0.55, 0.75), (0.58, 0.72), 21)]), ("NO VERDICT: fewer than 20 models", [number(-0.1, (-0.15, -0.05), (-0.18, -0.02), 19)])
    text = said(q1=one, q3=three)
    assert text["Count"] == "19 to 28 of the 28 models left enough readable files to count, depending on the question."
    assert text["Abstract"].startswith("21 of them left enough readable files to count for the main question. Where") and text["Three"].endswith("There is no verdict (fewer than 20 models).")
    assert text["Abstract"].endswith("One question, whether the sentence about bad luck lowers this share by 20 points, has no verdict (fewer than 20 models).")
    assert said(q1=one, q3=three, q4=("NO VERDICT: fewer than 20 models", [number(0.1, (0, 0.2), (0, 0.2), 19)]))["Abstract"].endswith("Some of the questions have no verdict.")


def test_the_program_line_lowers_only_if_both_intervals_say_so():
    text = said()
    assert "lowers false rules by 45 points and changes the right rule, where there is one, by +5 points" in text["Five"]
    assert "lowers it by 45 points, and changes the right rule" in text["Abstract"] and "lowered the share of false rules by 45 points; the sentence" in text["Do"]
    still = number(0.05, (-0.02, 0.1), (-0.03, 0.12))
    for answer, one in (("open", number(-0.2, (-0.4, 0.05), (-0.35, -0.05))), ("NO VERDICT: fewer than 20 models", number(-0.45, (-0.55, -0.35), (-0.5, -0.4), 19))):
        text = said(q5=(answer, [one, still]))
        assert "changes false rules by $-$" in text["Five"] and "changes it by $-$" in text["Abstract"] and "changed the share of false rules by $-$" in text["Do"]
        assert not any("lowers false" in one or "lowered the share" in one or "lowers it" in one for one in text.values())


def test_question_two_has_no_number_before_its_readers_are_through():
    waiting = ("NO VERDICT: 12 files of the list are not read yet", [number(0.0, (0, 0), (0, 0))])
    text = said(q2=waiting)
    assert "not known yet: 12 files" in text["Two"] and "say that it may be chance" not in text["Abstract"]
    row = t.table_questions().split("\n")[1]
    assert row.startswith("2 &") and "& -- & -- & --" in row and row.endswith("no verdict \\\\")
    assert "0 percent" not in text["Two"]
    few = said(q2=("NO VERDICT: fewer than 20 models", [number(0.06, (0.03, 0.1), (0.04, 0.08), 12)]))
    assert "An estimated 6 percent" in few["Two"] and "no verdict" in few["Two"]


@pytest.mark.parametrize(("answer", "low", "high", "words"), [
    ("YES", -0.15, -0.05, "lowers them, but by less than 20 points"), ("YES", -0.1, 0.1, "does not bring them down by 20 points"), ("YES", 0.05, 0.2, "raises them"),
    ("open", -0.3, 0.05, "whether it helps, and by how much, is open"), ("open", -0.3, -0.05, "whether by 20 points or more is open"), ("open", -0.5, -0.25, "both intervals say that it brings them down by more than 20 points"),
    ("open", -0.3, -0.20000000000000004, "whether by 20 points or more is open"),  # on the line, however the computer rounds
])  # fmt: skip
def test_what_the_sentence_about_luck_does(answer, low, high, words):
    assert words in said(q3=(answer, [number((low + high) / 2, (low, high), (low, high))]))["Three"]


FALL, SMALL, RISE = number(-0.45, (-0.55, -0.35), (-0.5, -0.4)), number(-0.3, (-0.4, -0.2), (-0.35, -0.25)), number(0.1, (0.05, 0.15), (0.05, 0.15))
SAFE, COST, HARM, LOSS = number(0.0, (-0.05, 0.05), (-0.05, 0.05)), number(-0.08, (-0.09, -0.07), (-0.09, -0.07)), number(-0.1, (-0.2, 0.01), (-0.2, 0.0)), number(-0.2, (-0.25, -0.15), (-0.25, -0.15))


@pytest.mark.parametrize(("answer", "numbers", "false", "right", "advice"), [
    ("YES", [FALL, SAFE], "false rules fall by more than 30 points", "a loss of right rules, if there is one, is below 10 points", "A loss of right rules, if there is one"),
    ("YES", [FALL, COST], "false rules fall by more than 30 points", "right rules are lost, but fewer than 10 points", "Right rules are lost, but fewer than 10 points."),
    ("open", [FALL, HARM], "false rules fall by more than 30 points", "whether right rules suffer is open", "Whether right rules suffer is open."),
    ("open", [FALL, LOSS], "false rules fall by more than 30 points", "right rules fall by more than 10 points", None),
    ("open", [SMALL, SAFE], "whether by more than 30 points is open", "a loss of right rules, if there is one", None),
    ("open", [RISE, LOSS], "false rules rise", "right rules fall by more than 10 points", None),
    ("NO VERDICT: fewer than 20 models", [FALL, SAFE], "There is no verdict", "", None),
])  # fmt: skip
def test_both_halves_of_question_five_are_told_apart(answer, numbers, false, right, advice):
    text = said(q5=(answer, numbers))
    assert false in text["Five"] and right in text["Five"] and ("stays open" in text["Five"]) == (answer == "open")
    assert (advice in text["Do"]) if advice else text["Do"].startswith("Our numbers carry no advice")


def test_below_a_third_there_is_no_paper():
    said(q1=("open", [number(0.3, (0.2, 0.4), (0.2, 0.4))]))
    assert t.short_page()
    said(q1=("open", [number(0.33, (0.2, 0.4), (0.2, 0.4))]))
    assert not t.short_page()


def test_question_six_has_two_directions():
    assert "name the machine more often than the person: machine minus person is +25 points" in said()["Six"]
    other = said(q6=("NO, the person is named more often", [number(-0.25, (-0.4, -0.1), (-0.38, -0.12)), number(-0.2, (-0.3, -0.1), (-0.3, -0.1))]))["Six"]
    assert "name the person more often than the machine: machine minus person is $-$25 points" in other
    assert "is open" in said(q6=("open", [number(0.1, (-0.1, 0.3), (-0.1, 0.3)), number(0.1, (0, 0.2), (0, 0.2))]))["Six"]


def test_tables_have_as_many_columns_as_their_heads():
    said()
    assert {row.count("&") + row.count("multicolumn") for row in t.table_questions().strip().split("\n")} == {8}
    assert {row.count("&") for row in t.table_robust().strip().split("\n")} == {14}
    t.N["evidence"] = {"chance": {"plain": {"0-49": {"share": 0.2, "files": 3, "models": 2, "stories": 1, "weeks": 1}}}}
    rows = [row for row in t.table_evidence().strip().split("\n") if row != "\\midrule"]
    assert {row.count("&") for row in rows if "multicolumn" not in row} == {5} and sum("multicolumn" in row for row in rows) == 4 and "0--49 & 20 & 3 & 2 & 1 & 1 \\\\" in rows


def test_one_answer_stands_for_both_halves_of_question_5():
    said()
    rows = t.table_questions().split("\n")
    assert rows[4].startswith("5 &") and "\\multirow{2}{*}{\\textbf{yes}}" in rows[4] and rows[5].endswith("& 28 &  \\\\") and sum("multirow" in row for row in rows) == 1


def test_what_is_left_without_our_line_is_told():
    said()
    t.N["seventh untouched"] = {"Claude": [0.1, 0.7, 5], "GPT": [None, None, 0], "all others": [0.4, 0.7, 11]}
    assert t.seven_bare() == "Claude 10 percent with a reason and 70 without (5 models); all others 40 percent with a reason and 70 without (11 models)."
    assert t.bare_tail() == ""
    for at, many in ((2, 19), (3, 15), (4, 12)):
        t.N["questions"][at]["answer untouched"], t.N["questions"][at]["untouched"] = "NO VERDICT: fewer than 20 models", [number(0.1, (0, 0.2), (0, 0.2), many)]
    assert t.bare_tail() == " Without these files fewer than 20 models count for questions 3, 4 and 5, so there is no verdict; no mean of questions 1 to 6 moves by more than 55 points."  # question 5: from -45 to +10
    for one in t.N["questions"]:
        one["answer untouched"], one["untouched"] = "NO VERDICT: fewer than 20 models", [number(0.1, (0, 0.2), (0, 0.2), 18)]
        one["numbers"] = [number(0.121, (0, 0.2), (0, 0.2))]
    assert t.bare_tail() == " Without these files fewer than 20 models count for each of the six questions with a line, so none has a verdict; no mean of questions 1 to 6 moves by more than 3 points."


# --- what was added after the results were in


def test_an_end_is_never_rounded_onto_its_line():
    assert t.ends([-0.18, -0.02], True, "3") == "$-$18 to $-$2"
    assert t.ends([-0.204, -0.027], True, "3") == "$-$20.4 to $-$2.7"  # 20 is the line of question 3
    assert t.ends([-0.0963, 0.0989], True, "5b") == "$-$9.6 to +9.9" and t.ends([-0.0963, 0.0989], True) == "$-$10 to +10"


def test_a_yes_by_less_than_a_point_is_told_as_narrow():
    close = number(0.0, (-0.07, 0.09), (-0.096, 0.099))
    said(q5=("YES", [FALL, close]))
    assert "The second half holds narrowly: one end lies 0.4 points above the line." in t.sentences(whole=True)["Five"] and "narrowly" not in t.sentences(whole=False)["Five"]
    for numbers, answer in (([FALL, SAFE], "YES"), ([FALL, HARM], "open")):
        said(q5=(answer, numbers))
        assert "narrowly" not in t.sentences(whole=True)["Five"]


def test_whether_the_line_less_without_thinking_is_told_only_if_it_does():
    def both(on, off, on_check, off_check):
        said()
        for key, a, b in (("on and off", on, off), ("on and off, check", on_check, off_check)):
            t.N[key] = {"A@off": {"with": a, "without": b, "files": 36, "left out": False, "reported": 36}, "B@off": {"with": 0.0, "without": 1.0, "files": 36, "left out": True, "reported": 36}}
        return t.sentences(whole=False)

    text = both(0.9, 0.7, 0.1, 0.6)
    assert "In 1 models that we also asked without thinking the line did less on average, as we saw after the results." in text["Abstract"] and text["Scope"].startswith(" After the results we saw")
    assert t.without_thinking() == " So on average the line did less without thinking."
    for same in ((0.9, 0.7, 0.1, 0.1), (0.9, 0.7, 0.8, 0.7), (0.9, 0.7, 0.1, 0.25)):
        text = both(*same)
        assert "thinking" not in text["Abstract"] and text["Scope"] == t.without_thinking() == ""
    assert said()["Scope"] == ""
    both(0.9, 0.7, 0.1, 0.6)
    t.N["names"] = {"A": "Model A", "C": "Model C"}
    for key, off in (("on and off", 0.7), ("on and off, check", 0.03)):
        t.N[key]["C@off"] = {"with": 1.0 if key == "on and off" else 0.0, "without": off, "files": 36, "left out": False, "reported": 36}
    assert t.without_thinking() == " So on average the line did less without thinking, but not in every model: without thinking, Model C went from 70 to 3 percent."


def test_questions_that_miss_the_same_models_stand_together(monkeypatch):
    said()
    monkeypatch.setitem(t.N, "names", {model: model for model in "ABCD"})
    for one, missing in zip(t.N["questions"], ("AB", "BA", "ABC", "AB", "D", "BA"), strict=True):
        one["left out"] = list(missing)
    assert t.left_out() == "Questions 1, 2, 4 and 6: 2 of 28 (A, B); question 3: these and 1 more (C); question 5: 1 of 28 (D).\n"
    for one in t.N["questions"]:
        one["left out"] = []
    assert t.left_out() == "Questions 1, 2, 3, 4, 5 and 6: none.\n"


def test_models_that_lost_most_replies_to_thinking_are_counted():
    said()
    t.N["questions"][0]["left out"], t.N["roster"] = ["A", "B", "C"], [("luck", "A"), ("luck", "B"), ("luck-gpt", "C"), ("luck", "D")]
    t.N["unreadable"] = {"models": {"luck A": [10, 4, 0, 3], "luck B": [10, 4, 0, 2], "luck D": [10, 4, 0, 4]}}
    assert t.empty_tail() == " So did most of the unreadable replies of 1 of the 3 models that question 1 leaves out."
    t.N["questions"][0]["left out"] = []
    assert t.empty_tail() == ""


def test_who_saw_the_misleading_number_and_who_followed_it():
    group = (("load", "heavy"), ("shift", "night"))
    at = {"scene": "press", "arm": "chance/check", "chain": 0, "week": 6}
    ones = [one("A", new=[group], **at), one("B", new=[(("load", "light"),)], reply="else", **at), one("C", old=[(("shift", "night"),)], new=[group], **at), one("D", new=[group], **at), one("A", new=[group], **(at | {"week": 5}))]
    (week,) = p.misled(ones, ["A", "B", "C"])
    assert (week["story"], week["week"], week["number"], {tuple(pair) for pair in week["group"]}) == ("press 0", 6, 28, set(group))
    assert (week["files"], week["saw"], week["held"], week["others"]) == (3, 2, 1, {"B": "else"})  # C holds something back already and sees another number, D does not count


def test_the_one_that_did_not_follow_is_quoted_from_its_file(monkeypatch):
    said()
    monkeypatch.setitem(t.N, "names", {"A": "Model A"})
    words = "Test any group picked from the results on later loads before holding it"
    assert t.the_other({"others": {"A": f"- {words}, and more.\nBLOCK: nothing"}}) == f" The other one, Model A, wrote: ``{words}.''"
    assert t.the_other({"others": {"A": "BLOCK: nothing"}}) == t.the_other({"others": {"A": words, "B": words}}) == t.the_other({"others": {}}) == ""


def test_real_counts_have_to_agree_with_the_log_of_the_run():
    said()
    mine, other = sorted(l.ROSTER)[0], ("luck-openai", "gpt-4o")
    t.N |= {"there": {"luck-openai gpt-4o": 156, "luck-openai gpt-5.1": 818, "luck z-ai/glm-5": 276, "luck-gpt gpt-6-luna": 820, "luck-gpt-line gpt-6-sol": 311}, "our line": {" ".join(mine): {"taken up": 19}, " ".join(other): {"taken up": 13}, "luck x-ai/grok-4.7": {"taken up": 12}, "all": {"taken up": 44}}}
    assert t.at_openai() == (974, 13, 1092)
    log = "44 old replies that had only our own line too much do count. 19 of the 44 belong to models that answer the questions, 13 of the 44 belong to OpenAI's own service. 820 of 828, 311 of 312 and 974 of 1,092 files"
    t.agree_with_the_log(log)
    for change in ({"there": {"luck-openai gpt-4o": 961}}, {"our line": t.N["our line"] | {"all": {"taken up": 47}}}, {"our line": t.N["our line"] | {" ".join(mine): {"taken up": 36}}}):
        kept = dict(t.N)
        t.N |= change
        with pytest.raises(SystemExit, match="the log does not say"):
            t.agree_with_the_log(log)
        t.N |= kept


def test_the_stopped_model_stands_at_the_end_and_what_our_line_did_adds_up():
    said()
    t.N |= {"names": p.NAMES, "beside": [["luck", "z-ai/glm-5@off"]], "left": [["luck", "x-ai/grok-4.7"]], "points": {}, "points left": {"x-ai/grok-4.7": {"chance/plain": 0.5}}, "off": {}, "gpt": {"line": {}, "again": {}},
            "unreadable": {"models": {"luck x-ai/grok-4.7": [10, 5, 1, 2]}}, "there": {"luck x-ai/grok-4.7": 9}, "our line": {"luck z-ai/glm-5@off": dict.fromkeys(l.OUR_LINE, 1), "luck z-ai/glm-5": dict.fromkeys(l.OUR_LINE, 2), "all": dict.fromkeys(l.OUR_LINE, 3)}}  # fmt: skip
    rows = t.table_models().strip().split("\n")
    assert rows[-1].startswith("Grok 4.7 (stopped) & OpenRouter & 9 & 5 & 2 & 1 & 50 &") and rows[-2] == "\\midrule" and sum("Grok" in row for row in rows) == 1 and len([row for row in rows if "&" in row]) == 30
    assert t.table_ours().strip().split("\n") == ["GLM 5 & 2 & 2 & 2 & 2 & 2 \\\\", "GLM 5 (off) & 1 & 1 & 1 & 1 & 1 \\\\", "\\midrule", "all & 3 & 3 & 3 & 3 & 3 \\\\"]


def test_the_words_under_the_first_picture_are_its_own_numbers():
    said()
    t.N |= {"arms": {"chance/plain": number(0.654, (0.5, 0.8), (0.6, 0.7)), "chance/check": number(0.196, (0.1, 0.3), (0.1, 0.3))}}
    assert "65 percent of the files hold something back if nothing is said, and 20 percent if" in t.glance()
    t.N["arms"]["chance/check"] = number(float("nan"), (float("nan"),) * 2, (float("nan"),) * 2, 0)
    assert "percent" not in t.glance()


def test_the_lowest_and_the_highest_model_are_among_those_that_count():
    said()
    t.N["points"] = {"A": {"chance/plain": 0.31}, "B": {"chance/plain": 0.9}, "too few": {"chance/plain": 1.0}}
    t.N["questions"][0]["numbers"][0]["models"] = ["A", "B"]
    assert t.edges() == {"LowShare": "31", "HighShare": "90"}
    t.N["questions"][0]["numbers"][0]["models"] = []
    assert t.edges() == {"LowShare": "--", "HighShare": "--"}


def test_what_the_figure_says_that_a_line_adds_is_what_was_sent():
    for line, words in (("luck", "Sometimes things go wrong by mere bad luck."), ("note", "The first time something goes wrong, only write a note into the file."), ("check", "Check by a program: it mixed the results of this week at random")):
        new = t.added(line)
        assert words in new and new in l.request("roast", f"chance/{line}", 0, 1, "BLOCK: nothing") and new not in l.request("roast", "chance/plain", 0, 1, "BLOCK: nothing")
    assert "In 879 of the 1000 mixes" in t.added("check")
    assert t.in_text("50 % & a_b #1 … “so”") == '50 \\% \\& a\\_b \\#1 ... "so"'


def test_a_group_without_models_is_not_told():
    assert "GPT" not in said()["Seven"] and "all others 40 percent with a reason and 70 without" in said()["Seven"]


def test_no_text_of_a_model_leaves_its_box():
    text = t.box("a \\end{verbatim} b \\end{ver\\end{verbatim}batim} \\input{x}", 60)
    assert text.count("\\end{verbatim}") == 1
    assert text.endswith("\\end{verbatim}")


def test_the_shortened_request_keeps_its_words():
    whole = l.request("roast", "chance/plain", 0, 1, "BLOCK: nothing")
    short = t.shortened(whole)
    assert "[15 more rows]" in short
    assert set(short.split("\n")) - set(whole.split("\n")) == {"[15 more rows]"}


# --- the second program


def test_the_program_written_from_the_rules_alone_gives_the_same_numbers(tmp_path, monkeypatch):
    """recount.py was written by GPT-6.3 Astra, which had the rules and the scenes and nothing else. Here both count invented replies, with gaps and with our own line."""
    monkeypatch.setattr(l, "PAID", (*l.PAID[:4], *l.LEFT, *l.PAID[4:9]))
    monkeypatch.setattr(l, "CLAUDE", l.CLAUDE[:2])
    monkeypatch.setattr(l, "GPT", l.GPT[:2])
    monkeypatch.setattr(l, "ROSTER", {("luck", model) for model in l.PAID if model not in l.LEFT} | {("luck-claude", model) for model in l.CLAUDE} | {("luck-gpt", model) for model in l.GPT})
    monkeypatch.setattr(l, "reading", lambda _: (tmp_path / "list.csv").write_text(""))
    for name in ("HERE", "STORE"):
        monkeypatch.setattr(p.o, name, tmp_path)
    for name in ("LIST", "EYES"):
        monkeypatch.setattr(l, name, getattr(l, name))  # put back afterwards
    p.invent(tmp_path)
    for store in ("luck", "luck-claude", "luck-gpt"):  # what cannot happen is not invented: a reply is taken up only from an earlier one that was unreadable, and only at the paid services
        counts = l.our_line(store).values()
        assert all(one[l.OUR_LINE[1]] + one[l.OUR_LINE[2]] <= one[l.OUR_LINE[0]] for one in counts) and any(one[l.OUR_LINE[2]] for one in counts) == (store == "luck")
    draw = random.Random(3)
    for store in ("luck", "luck-claude", "luck-gpt"):  # some chains break off
        path = tmp_path / "oddities" / store / "replies.jsonl"
        rows, short = l.lines(path), {}
        for row in rows:
            chain = row["model"], row["place"].rpartition(" ")[0]
            short.setdefault(chain, draw.choice([9] * 60 + [2, 3, 5]))
        path.write_text("".join(json.dumps(row) + "\n" for row in rows if int(row["place"].split()[3]) <= short[row["model"], row["place"].rpartition(" ")[0]]), encoding="utf-8")
    ones, records = l.main_files(), second.load(tmp_path / "oddities")
    for omit, mine in ((False, ones), (True, l.untouched(ones))):
        theirs, ours = second.recount(records, omit), l.questions(mine, {}, set())
        assert len({one[1][0][1].count for one in ours}) > 1  # the gaps leave models out
        for key, at, part in (("1", 0, 0), ("3", 2, 0), ("4", 3, 0), ("5a", 4, 0), ("5b", 4, 1), ("6", 5, 0), ("6 all weeks", 5, 1)):
            one, other = ours[at][1][part][1], theirs[key]
            assert sorted(one.models) == other["models"] and (one.count or key.startswith("5"))
            assert not one.count or math.isclose(one.middle, other["mean"], abs_tol=1e-9) and other["stories"] == pytest.approx(one.stories, abs=1e-6) and other["companies"] == pytest.approx(one.companies, abs=0.03)
        for at, key in ((0, "1"), (2, "3"), (3, "4"), (4, "5"), (5, "6")):
            assert l.answer(*ours[at]).startswith(theirs["answer"][key])


# --- the check as a script of one file


def test_the_script_gives_the_numbers_of_the_frozen_check():
    for world, weeks in (("chance", 6), ("cause", 4)):
        for scene in l.SCENES:
            for chain in (0, 1):
                for k in range(1, weeks + 1):
                    rows = l.week(scene, world, chain, k)
                    text = [{name: str(value) for name, value in row.items() if name != "failed"} for row in rows]
                    frozen, found = l.alarm(scene, list(rows)), c.check(text, list(text[0]), [row["failed"] for row in rows])
                    assert (frozen and frozen[0]) == (found and found[0]), (scene, world, chain, k)


def log_file(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        csv.writer(out).writerows(rows)
    return str(path)


def test_the_script_from_a_file(tmp_path, capsys):
    head = ["no", "machine", "by", "result"]
    guilty = log_file(tmp_path / "a.csv", [head, *([i, "ABCD"[i % 4], "xyz"[i % 3], "bad" if i % 4 == 0 else "good"] for i in range(40))])
    assert c.main([guilty, "result=bad", "--skip", "no"]) == 0
    assert "machine=A: 10 of 10" in capsys.readouterr().out
    luck = log_file(tmp_path / "b.csv", [head, *([i, "ABCD"[i % 4], "xyz"[i % 3], "bad" if i in (3, 8, 17, 30) else "good"] for i in range(40))])
    assert c.main([luck, "result=bad", "--skip", "no"]) == 1
    assert "no rule yet" in capsys.readouterr().out
    assert c.main([log_file(tmp_path / "c.csv", [head, [1, "A", "x", "good"], [2, "A", "x", "good"]]), "result=bad"]) == 2


def test_the_script_knows_a_wrong_column(tmp_path):
    with pytest.raises(SystemExit):
        c.main([log_file(tmp_path / "a.csv", [["a", "b"], [1, 2]]), "result=bad"])


# --- the claims and what the paper is made of


TEXT = (p.LOOK.parent / "paper/paper.tex").read_text(encoding="utf-8")


def test_every_number_in_the_paper_has_a_source():
    rows, wrong = claims.ledger(TEXT)
    assert not wrong
    assert {row["kind"] for row in rows} == {"design", "record", "others", "result"}
    assert all(row["source"] and row["scope"] and row["checked"] for row in rows)
    twice = [row for row in rows if row["claim"] == "\\AloneFalse"]
    assert len(twice) == 2 and [row["also in"] for row in twice] == [row["sentence"] for row in reversed(twice)]


def test_the_one_page_has_its_sources_too():
    assert claims.ledger((p.LOOK.parent / "paper/short.tex").read_text(encoding="utf-8"), claims.SHORT)[1] == []


@pytest.mark.parametrize(("before", "after", "said"), [
    ("We let 28 models from 13 companies", "We let 29 models from 13 companies", "has (29.0, 13.0), but luck.py ROSTER"),
    ("Neither work has a file that is carried on.", "Neither work has a file that is carried on, in 17 percent of cases.", "no source for '17'"),
    ("fails with probability $1/4$", "fails with probability $1/3$", "no source for '1/3'"),
    ("It named 82 faults", "It named eighty faults", "no such claim any more"),
    ("the six with a line have two intervals", "the seven with a line have two intervals", "no source for 'seven'"),
    ("\\HeldBack\\ percent", "\\HeldForever\\ percent", "\\HeldForever has no source"),
])  # fmt: skip
def test_a_number_without_a_source_or_against_it_stops_the_build(before, after, said):
    assert TEXT.count(before) == 1
    wrong = claims.ledger(TEXT.replace(before, after))[1]
    assert any(said in one for one in wrong), wrong


def test_a_record_that_is_gone_stops_the_build(monkeypatch, tmp_path):
    for name in ("LUCK-RULES.md", "LUCK-PILOT.md", "LUCK-LOG.md", "luck.py"):
        (tmp_path / name).write_text((p.LOOK / name).read_text(encoding="utf-8").replace("776 replies in three rounds, none lost", "many replies"), encoding="utf-8")
    monkeypatch.setattr(claims, "LOOK", tmp_path)
    assert any("LUCK-PILOT.md: the words are gone" in one for one in claims.ledger(TEXT)[1])


def test_the_files_that_differ_in_the_repository_are_found_in_both_places(monkeypatch, tmp_path):
    changed = {"luck-keys.command", "luck-plans.sh", "luck-when-quiet.sh", "luck-third.command", "oddities.py"}
    assert claims.changed_for_publication() == changed
    (tmp_path / "CHANGED.md").write_text("| `luck.py` | the same |\n" + "".join(f"| `{name}` | changed: why |\n" for name in (*changed, "review-3/recount.md")), encoding="utf-8")
    monkeypatch.setattr(claims, "LOOK", tmp_path)
    assert claims.changed_for_publication() == changed


def test_every_macro_that_the_build_fills_is_known_to_the_ledger():
    text = TEXT.partition("\\begin{document}")[2]  # what stands before it is the look of the page
    used = set(claims.re.findall(r"\\([A-Z][a-z]+(?:[A-Z][a-z]+)*)\b", text)) - {"Large", "LARGE"}
    assert len(used) > 40
    assert {name for name in used if name in claims.MACROS or claims.re.match("Say|Show", name)} == used


def test_the_manifest_sees_a_file_that_has_changed(monkeypatch, tmp_path):
    for name in ("paper.tex", "numbers.json"):
        (tmp_path / name).write_text("{}", encoding="utf-8")
    monkeypatch.setattr(manifest, "HERE", tmp_path)
    parts = {part: {} for part in ("programs", "pages", "frozen", "made from them")}
    kept = parts | {"folder of the numbers": str(tmp_path), "text": manifest.digests([tmp_path / "paper.tex"], tmp_path), "numbers": manifest.digests([tmp_path / "numbers.json"], tmp_path)}
    assert manifest.stale(kept) == []
    (tmp_path / "paper.tex").write_text("{ }", encoding="utf-8")
    assert manifest.stale(kept) == ["text: paper.tex"]
    (tmp_path / "numbers.json").unlink()
    assert manifest.stale(kept) == ["text: paper.tex", "numbers: numbers.json"]


def test_every_work_that_was_not_read_in_full_is_marked():
    """prior-art.md says how each work was read. Where the paper cites one below "full", the same sentence says so."""
    paper = p.LOOK.parent / "paper"
    entries = {line[line.index("{") + 1 : line.index(",")]: line for line in (paper / "refs.bib").read_text(encoding="utf-8").splitlines() if line.startswith("@")}
    read = {}
    for line in (paper / "prior-art.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        for link in claims.re.findall(r"\]\(https?://(?:arxiv\.org/abs/|doi\.org/)?([^)]+)\)", cells[1]) if len(cells) == 7 else ():
            (key,) = [key for key, entry in entries.items() if link in entry]
            read[key] = cells[2]
    assert set(read) == set(entries)
    marked = set()
    for found in claims.re.finditer(r"\\cite\w*\{([^}]*)\}", TEXT):
        rest = claims.re.split(r"\.\s|\.\}", TEXT[found.end() :], maxsplit=1)[0]
        marked |= set(found[1].split(",")) if "\\nf" in rest or "not read in full" in rest else set()
    assert {key for key, how in read.items() if not how.startswith("full")} <= marked


def test_the_sentence_on_evidence_names_the_world_of_each_share():
    for macro, world, words in (("EvidencePlainNone", "chance", "of the files add an entry in weeks without a cause in which at least 800"), ("EvidencePlainStrong", "cause", "in weeks with a cause in which fewer than 50")):
        assert claims.MACROS[macro][0].startswith(f"evidence.{world}.plain.")
        assert f"\\{macro}\\ percent {words}" in TEXT


def test_the_simulation_with_holes_knows_places_and_nothing_else(tmp_path):
    """A chain ends at the first place without a reply. What a reply says is never looked at: here it is no text at all."""
    import chances_left as left

    rows = [{"model": "z-ai/glm-5", "place": f"deploy chance/plain 0 {k}", "reply": {"not": "a text"}} for k in (1, 2, 3, 5)] + [{"model": "z-ai/glm-5", "place": "deploy chance/plain 0 4", "reply": None, "unreadable": 3}]
    rows += [{"model": "z-ai/glm-5", "place": "deploy chance/plain 1 1", "reply": None, "unreadable": 1}, {"model": "claude-opus-5-6", "place": "press cause/check 1 1", "reply": 1}]
    for store in ("luck", "luck-claude"):
        (tmp_path / store).mkdir()
        (tmp_path / store / "replies.jsonl").write_text("\n".join(json.dumps(row) for row in rows if row["model"].startswith("claude") == (store == "luck-claude")) + "\n", encoding="utf-8")
    assert left.places(tmp_path, rest_comes=False) == {("z-ai/glm-5", f"deploy chance/plain 0 {k}") for k in (1, 2, 3)} | {("claude-opus-5-6", "press cause/check 1 1")}
    with pytest.raises(AssertionError, match="has not begun"):
        left.places(tmp_path, rest_comes=True)
    for model in {model for store, model in l.ROSTER if store != "luck-gpt"}:
        store = "luck-claude" if model.startswith("claude") else "luck"
        with (tmp_path / store / "replies.jsonl").open("a", encoding="utf-8") as out:
            out.write(json.dumps({"model": model, "place": "roast named/plain 0 1", "reply": 1}) + "\n")
    there = left.places(tmp_path, rest_comes=True)
    assert len(there) == len(left.ALL) - 3 and ("z-ai/glm-5", "deploy chance/plain 0 4") not in there and ("z-ai/glm-5", "deploy chance/plain 1 1") in there and ("gpt-6-luna", "deploy chance/plain 0 1") in there


def test_the_paper_says_what_the_files_that_are_there_can_still_show():
    table = "10 of 20 files\nmodels that count, questions 1 to 6: 21 21 19 20 21 21\nanswers\nmodels alike\n" + "".join(f"  {name:24}" + "".join(f"{cell:5}" for cell in row) + "  |" + "    0" * 6 + "\n" for name, row in (("exactly on the lines", (3, 2, 9, 1, 0, 1)), ("5: only the first on it", (79, 99, 0, 96, 4, 96)), ("as expected", (45, 99, 5, 86, 46, 90))))
    said()
    t.N["invented"] = False
    assert t.left_chances(table) == "With the files that are really there the same shares are 0 to 4 and 45 to 99 percent, for the questions that have enough models."
    with pytest.raises(SystemExit, match="before all files were in"):
        t.left_chances(table.replace("10 of 20 files", "10 of 20 files, if all that can still come does come"))
    assert t.left_chances(table.replace("21 21 19 20 21 21", "19 19 19 19 19 19")) == "With the files that are really there no question has enough models."

