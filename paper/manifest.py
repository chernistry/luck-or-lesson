#!/usr/bin/env python3
"""What a built paper is made of: the digest of every file that goes in and of every file that comes out.

    python -B manifest.py NUMBERS [RUN]     after a build: writes build/MANIFEST.json. NUMBERS is the folder with numbers.json and the pictures, RUN the folder with oddities/
    python -B manifest.py --check           says what has changed since then, and ends with 1 if the paper is out of date

build.sh calls the first form. A PDF without its manifest, or with one that does not fit any more, is no candidate for a reader.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOOK = next(path for path in (HERE.parent / "close-look", HERE.parent / "experiment") if path.is_dir())  # its name in the study, and in the published repository
sys.path.insert(0, str(LOOK))
import luck as l  # noqa: E402
import luck_third as third  # noqa: E402

TEXT = ("paper.tex", "short.tex", "scheme.tex", "refs.bib")
PROGRAMS = ("build.sh", "paper_numbers.py", "paper_tex.py", "paper_figures.py", "claims.py", "manifest.py", "chance_check.py", "recount.py", "chances_left.py", "chances-left.txt", "test_paper.py")
PAGES = ("PAPER-PLAN.md", "LAB.md", "prior-art.md", "rights.md", "evidence-assessment.md")  # beside the paper; a reader gets them with it
STORES = ("luck", "luck-openai", "luck-claude", "luck-gpt", "luck-gpt-line")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digests(paths: list[Path], base: Path) -> dict[str, str]:
    return {str(path.relative_to(base)): digest(path) for path in sorted(paths) if path.is_file()}


def third_as_frozen() -> bool:
    """The five files of the third version are those of its freeze. In the published repository the list has another name."""
    listed = next((path for path in (third.FROZEN, LOOK / "FROZEN-THIRD.sha256") if path.exists()), None)
    return listed is not None and all((LOOK / name).exists() for name in third.FILES) and third.digests() == listed.read_text(encoding="utf-8")


def made_of(numbers: Path, run: Path | None) -> dict[str, object]:
    found, which = json.loads((numbers / "numbers.json").read_text(encoding="utf-8")), (HERE / "generated/which").read_text(encoding="utf-8").strip()
    stores = [run / "oddities" / store / name for store in STORES for name in ("replies.jsonl", "money.csv")] + [run / path.name for path in (l.LIST, *l.EYES)] if run else []
    return {
        "made": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}", "numbers are": "INVENTED" if found["invented"] else "real", "files counted": f"{found['files']} of {found['wanted']}",
        "for a reader": {"paper": f"build/{which}.pdf", "claims": "build/claim-ledger.csv", "how it was made": f"../{LOOK.name}/LUCK-LOG.md", "what the numbers allow": "evidence-assessment.md"},
        "frozen programs unchanged": not l.changed(), "third version unchanged": third_as_frozen(), "folder of the numbers": str(numbers),
        "text": digests([HERE / name for name in TEXT], HERE), "programs": digests([HERE / name for name in PROGRAMS], HERE), "pages": digests([HERE / name for name in PAGES], HERE), "frozen": digests([LOOK / name for name in (*l.FILES, *third.FILES)], LOOK),
        "numbers": digests([numbers / "numbers.json", *numbers.glob("figure-*.pdf")], numbers), "stores": digests(stores, run) if run else "none: invented" if found["invented"] else "not given",
        "made from them": digests([*(HERE / "generated").glob("*"), HERE / f"build/{which}.pdf", HERE / "build/claim-ledger.csv"], HERE),
    }  # fmt: skip


def stale(kept: dict[str, object]) -> list[str]:
    """Files that differ from those of the build, or are gone."""
    bases = {"text": HERE, "programs": HERE, "pages": HERE, "frozen": LOOK, "numbers": Path(str(kept["folder of the numbers"])), "made from them": HERE}
    return [f"{part}: {name}" for part, base in bases.items() for name, was in dict(kept[part]).items() if not (base / name).is_file() or digest(base / name) != was]


def main() -> int:
    into = HERE / "build/MANIFEST.json"
    if sys.argv[1] == "--check":
        old = stale(json.loads(into.read_text(encoding="utf-8")))
        print("\n".join(["changed since the build:", *old]) if old else "the paper is made of what lies here")
        return int(bool(old))
    kept = made_of(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None)
    into.write_text(json.dumps(kept, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{kept['for a reader']['paper']} {digest(HERE / kept['for a reader']['paper'])[:12]}, numbers {kept['numbers are']}" + ("" if kept["frozen programs unchanged"] else "; NOT the frozen programs") + ("" if kept["third version unchanged"] else "; NOT the frozen third version"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
