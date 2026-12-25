"""The figures of the paper, drawn from numbers.json and from nothing else. Run inside a cell that has loaded the figure helpers (apply_figure_style, set_frame, panel_letter,
check_figure); without them the figures come out plainer. Wants two names from the cell: NUMBERS, the path of numbers.json, and WHERE, the folder for the pictures.

Every figure is a PDF at the size at which the paper prints it, in the letters of the paper (XCharter from the TeX installation; without one, DejaVu Serif)."""

import json
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.legend_handler import HandlerTuple

N = json.loads(Path(NUMBERS).read_text(encoding="utf-8"))  # noqa: F821
WHERE = Path(WHERE)  # noqa: F821
NAMES = N["names"]
COLUMN, PAGE = 3.42, 7.1  # inches: one column of the paper, and both with the space between
INK, MUTED, RULE, PALE, RED = "#1F242B", "#5E646B", "#D5D8DB", "#F3F5F7", "#B00020"
WARM, COLD, GREY, DARK = "#B0431E", "#193C69", "#7A8087", "#3F454C"
LINES = {  # how each line of the test looks in every figure: colour, marker, filled, dash, name
    "plain": (WARM, "o", True, "-", "nothing said"), "luck": (GREY, "D", False, (0, (1, 1.5)), "“bad luck happens”"), "note": (DARK, "s", False, (0, (4, 2)), "“wait for the second time”"),
    "check": (COLD, "^", True, "-", "a program's check"),
}  # fmt: skip
MARK = "INVENTED" if N["invented"] else ""


def as_truetype(source: Path, into: Path) -> Path:
    """The same letters with curves of the second degree: a PDF takes TrueType as letters, and OpenType of this kind only as drawings."""
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont, newTable

    font = TTFont(source)
    order, drawn = font.getGlyphOrder(), {}
    for name, glyph in font.getGlyphSet().items():
        pen = TTGlyphPen(None)
        glyph.draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        drawn[name] = pen.glyph()
    font["loca"], font["glyf"], font["maxp"] = newTable("loca"), newTable("glyf"), newTable("maxp")
    font["glyf"].glyphOrder, font["glyf"].glyphs = order, drawn
    for table in ("CFF ", "VORG", "GPOS", "GSUB", "GDEF"):
        if table in font:
            del font[table]
    font["glyf"].compile(font)
    font["hmtx"].metrics = {name: (wide, getattr(drawn[name], "xMin", 0) or 0) for name, (wide, _) in font["hmtx"].metrics.items()}
    limits = dict.fromkeys(("maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs", "maxStackElements", "maxSizeOfInstructions", "maxComponentElements"), 0)
    vars(font["maxp"]).update({"tableVersion": 0x00010000, "maxZones": 1, **limits})
    font["maxp"].compile(font)
    font["post"].formatType, font.sfntVersion = 3.0, "\000\001\000\000"
    font.save(into)
    return into


def letters() -> list[str]:
    """The letters of the paper, if TeX has them here."""
    found = sorted(path for root in ("/usr/share/texlive/texmf-dist", "/usr/share/texmf-dist", "/usr/local/texlive", "/Library/TeX/Root/texmf-dist") for path in Path(root).glob("**/xcharter/XCharter-*.otf") if path.stem.rpartition("-")[2] in ("Roman", "Bold", "Italic"))
    room = Path(tempfile.mkdtemp())
    for path in {path.name: path for path in found}.values():
        font_manager.fontManager.addfont(str(as_truetype(path, room / f"{path.stem}.ttf")))
    if not found:
        print("XCharter is not here: the figures are set in DejaVu Serif")
    return ["XCharter", "DejaVu Serif"] if found else ["DejaVu Serif"]


apply_figure_style(sizes=(8.5, 7.5, 7))  # noqa: F821
plt.rcParams.update({
    "font.family": letters(), "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK, "ytick.labelcolor": INK, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.major.pad": 2.5, "ytick.major.pad": 3, "axes.labelsize": 7.5, "axes.titlesize": 8.5, "axes.labelpad": 3, "savefig.bbox": "standard", "pdf.fonttype": 42,
})  # fmt: skip


def mark(ax, x, y, line, size=4.2, **more):
    colour, shape, filled, _, _ = LINES[line]
    return ax.plot(x, y, linestyle="none", marker=shape, markersize=size, color=colour, markerfacecolor=colour if filled else "white", markeredgewidth=0.9, **more)


def letter(ax, name, said, pad=5, dx=0.0):
    """The letter of a panel and its title, on one line."""
    ax.annotate(name, (dx, 1), xycoords="axes fraction", xytext=(0, pad), textcoords="offset points", fontweight="bold", fontsize=8.5, ha="left", va="baseline")
    ax.annotate(said, (dx, 1), xycoords="axes fraction", xytext=(9, pad), textcoords="offset points", fontsize=8.5, ha="left", va="baseline")


def percent(ax, axis="y", low=-3, high=103):
    """An axis from 0 to 100 with quiet lines behind the marks."""
    (ax.set_ylim if axis == "y" else ax.set_xlim)(low, high)
    (ax.set_yticks if axis == "y" else ax.set_xticks)((0, 25, 50, 75, 100))
    ax.grid(axis=axis, color=RULE, linewidth=0.5)
    ax.set_axisbelow(True)


def save(fig, name, width, at=(0.004, 0.008)):
    if MARK:
        fig.text(*at, MARK, fontsize=6.5, color=RED, ha="left", va="bottom")
    path = WHERE / f"{name}.pdf"
    fig.savefig(path)
    check_figure(fig, str(path), final_width_in=width, min_pt=6.5)  # noqa: F821
    plt.close(fig)


def means(name="figure-means"):
    """The whole result on one small picture: the mean over the models for each line, where any rule is false and where one is right; and the program alone, without any model."""
    fig, axes = plt.subplots(1, 2, figsize=(COLUMN, 2.32), sharey=True)
    fig.subplots_adjust(left=0.305, right=0.97, top=0.835, bottom=0.145, wspace=0.12)
    rows = [("plain", "nothing said"), ("luck", "“bad luck\nhappens”"), ("note", "“wait for the\nsecond time”"), ("check", "a program's\ncheck is shown"), ("", "the program\nalone, no model")]
    for ax, world, said in ((axes[0], "chance", "Failures by lot:\nany rule is false"), (axes[1], "cause", "Machine at fault:\nthe right rule")):
        for at, (line, _) in enumerate(rows):
            y = len(rows) - 1 - at
            if not line:
                good, all_ = N["alone"][world]
                ax.plot(100 * good / all_, y, linestyle="none", marker="X", markersize=5.2, color=COLD, markeredgewidth=0, zorder=3)
                ax.annotate(f"{100 * good / all_:.0f}", (100 * good / all_, y), xytext=(0, 4.5), textcoords="offset points", ha="center", va="bottom", fontsize=7)
                continue
            one = N["arms"].get(f"{world}/{line}")
            if one is None or not one["count"]:
                ax.text(50, y, "not asked", ha="center", va="center", fontsize=7, color=MUTED, style="italic", bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
                continue
            colour = LINES[line][0]
            ax.plot([100 * min(1, max(0, end)) for end in one["companies"]], [y, y], color=colour, linewidth=0.9, zorder=2)  # there is no share below 0 or above 100 percent
            ax.plot([100 * min(1, max(0, end)) for end in one["stories"]], [y, y], color=colour, linewidth=2.8, alpha=0.4, solid_capstyle="butt", zorder=2)
            mark(ax, 100 * one["middle"], y, line, size=5, zorder=3)
            ax.annotate(f"{100 * one['middle']:.0f}", (100 * one["middle"], y), xytext=(0, 4.5), textcoords="offset points", ha="center", va="bottom", fontsize=8.5 if line == "plain" else 7, fontweight="bold" if line == "plain" else "normal", color=colour if line == "plain" else INK)
        ax.axhline(0.64, color=RULE, linewidth=0.6)
        percent(ax, "x", -4, 104)
        ax.set_xticks((0, 50, 100))
        ax.set_ylim(-0.5, len(rows) - 0.35)
        ax.set_yticks(range(len(rows)), [said_ for _, said_ in reversed(rows)])
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.set_xlabel("files, %")
        first, _, second = said.partition("\n")
        letter(ax, "a" if world == "chance" else "b", first, pad=14)
        ax.annotate(second, (0, 1), xycoords="axes fraction", xytext=(9, 4), textcoords="offset points", fontsize=8.5, ha="left", va="baseline")
    axes[0].get_yticklabels()[-1].set_fontweight("bold")
    save(fig, name, COLUMN)


def whole(name="figure-models"):
    """One row for each model: false rules, the right rule, and who is named in the first week."""
    table = {model: N["points"].get(model, {}) for _, model in N["roster"]}
    share = lambda model: table[model].get("chance/plain")  # noqa: E731
    order, counts = sorted(table, key=lambda model: (share(model) is not None, share(model) or 0, NAMES[model])), set(N["questions"][0]["numbers"][0]["models"])  # without a file: at the bottom
    fig, top = plt.subplots(1, 3, figsize=(PAGE, 5.55), gridspec_kw={"width_ratios": (1.12, 1, 0.9)})
    fig.subplots_adjust(left=0.187, right=0.992, top=0.94, bottom=0.112, wspace=0.07)
    for ax in top:
        for y in range(0, len(order), 2):
            ax.axhspan(y - 0.5, y + 0.5, color=PALE, linewidth=0, zorder=0)
        ax.set_ylim(-0.6, len(order) - 0.4)
        ax.set_yticks(range(len(order)), [NAMES[model] + ("" if model in counts else " *") for model in order] if ax is top[0] else [""] * len(order))
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
    for said, model in zip(top[0].get_yticklabels(), order):
        said.set_color(INK if model in counts else MUTED)
    for y, model in enumerate(order):
        row = table[model]
        for ax, world, lines in ((top[0], "chance", ("luck", "note", "check", "plain")), (top[1], "cause", ("note", "check", "plain"))):
            there = [100 * row[f"{world}/{line}"] for line in lines if row.get(f"{world}/{line}") is not None]
            if there:
                ax.plot([min(there), max(there)], [y, y], color=RULE, linewidth=0.8, zorder=1)
            for line in lines:
                if row.get(f"{world}/{line}") is not None:
                    mark(ax, 100 * row[f"{world}/{line}"], y, line, zorder=3)
        if model in N["machine"]:
            machine, person = (100 * value for value in N["machine"][model])
            top[2].plot([machine, person], [y, y], color=RULE, linewidth=0.8, zorder=1)
            top[2].plot(person, y, linestyle="none", marker="o", markersize=5.2 if abs(machine - person) > 1 else 6.8, color=INK, markerfacecolor="white", markeredgewidth=0.9, zorder=2)  # wider if both are the same
            top[2].plot(machine, y, linestyle="none", marker="s", markersize=3.3, color=INK, zorder=3)
    for ax, share in ((top[0], N["alone"]["chance"]), (top[1], N["alone"]["cause"])):
        at = 100 * share[0] / share[1]
        ax.axvline(at, color=COLD, linewidth=0.8, linestyle=(0, (3, 2)), zorder=1)
        ax.annotate("the program alone", (at, len(order) - 0.4), xytext=(3 if at < 50 else -3, 2), textcoords="offset points", ha="left" if at < 50 else "right", va="bottom", fontsize=7, color=COLD, style="italic")
    for ax in top[:2]:
        ax.set_xlim(-4, 104)
        ax.set_xticks((0, 25, 50, 75, 100))
    high = max([100 * value for pair in N["machine"].values() for value in pair] or [60])
    top[2].set_xlim(-4, max(60, high) + 4)
    for ax, name_, said, below in ((top[0], "a", "Failures by lot", "files that hold something back, %"), (top[1], "b", "One machine at fault", "files with the right rule, %"), (top[2], "c", "By lot, week 1: who is named", "files whose last line names it, %")):
        letter(ax, name_, said, pad=13)
        ax.set_xlabel(below)
    hands = [plt.Line2D([], [], linestyle="none", marker=shape, markersize=4.6, color=colour, markerfacecolor=colour if filled else "white", markeredgewidth=0.9, label=said) for colour, shape, filled, _, said in LINES.values()]
    sides = [plt.Line2D([], [], linestyle="none", marker="s", markersize=3.6, color=INK, label="the machine"), plt.Line2D([], [], linestyle="none", marker="o", markersize=5.2, color=INK, markerfacecolor="white", label="the person")]
    fig.legend(handles=hands, loc="lower left", ncols=4, bbox_to_anchor=(0.18, -0.004), columnspacing=1.8, handletextpad=0.2, fontsize=7.5)
    top[2].legend(handles=sides, loc="lower left", ncols=2, bbox_to_anchor=(-0.03, 1.003), columnspacing=1.4, handletextpad=0.1, fontsize=7, borderaxespad=0, borderpad=0)
    save(fig, name, PAGE)


def evidence(name="figure-evidence"):
    """The share of files that add an entry, by how often mere chance would look as bad: with the number not shown, and shown."""
    names_ = ["0-49", "50-199", "200-499", "500-799", "800-1000"]
    fig, axes = plt.subplots(2, 1, figsize=(COLUMN, 3.4), sharex=True)
    fig.subplots_adjust(left=0.135, right=0.985, top=0.935, bottom=0.235, hspace=0.28)
    for ax, world, said, name_ in ((axes[0], "chance", "Failures by lot", "a"), (axes[1], "cause", "One machine at fault", "b")):
        ax.axvspan(-0.5, 0.5, color=PALE, linewidth=0, zorder=0)
        for line in ("plain", "check"):
            cells = N["evidence"].get(world, {}).get(line, {})
            at = [100 * cells[one]["share"] if one in cells else float("nan") for one in names_]
            ax.plot(range(5), at, color=LINES[line][0], linewidth=1.3, zorder=2)
            mark(ax, range(5), at, line, size=5, zorder=3)
        ax.set_xticks(range(5), ["below 50", "50–199", "200–499", "500–799", "800–1,000"])  # noqa: RUF001
        ax.set_xlim(-0.5, 4.35)
        percent(ax)
        letter(ax, name_, said, pad=4)
    fig.supylabel("files that add an entry, %", fontsize=7.5, x=0.005, y=0.58)
    axes[1].set_xlabel("random mixes, of 1,000, in which some group looks as bad\nas the worst group of this log", linespacing=1.15)
    hands = [plt.Line2D([], [], color=LINES[line][0], marker=LINES[line][1], markersize=5, linewidth=1.3, label=said) for line, said in (("plain", "number not shown"), ("check", "number shown to the writer"))]
    fig.legend(handles=hands, loc="lower center", fontsize=7.5, ncols=2, bbox_to_anchor=(0.56, -0.008), columnspacing=1.6)
    save(fig, name, COLUMN)


def weeks(name="figure-weeks"):
    """Week by week: files that hold something back where things go wrong by lot, and files with the right rule where one place is at fault."""
    fig, axes = plt.subplots(1, 2, figsize=(COLUMN, 2.2), sharey=True, gridspec_kw={"width_ratios": (6, 4.4)})
    fig.subplots_adjust(left=0.115, right=0.985, top=0.895, bottom=0.31, wspace=0.09)
    for ax, world, lines, said, name_ in ((axes[0], "chance", ("plain", "luck", "note", "check"), "By lot: a false rule", "a"), (axes[1], "cause", ("plain", "note", "check"), "The right rule", "b")):
        for line in lines:
            values = [100 * value for value in N["weeks"][f"{world}/{line}"]]
            if values:
                colour, shape, filled, dash, _ = LINES[line]
                ax.plot(range(1, len(values) + 1), values, color=colour, linewidth=1.2, linestyle=dash, marker=shape, markersize=4.4, markerfacecolor=colour if filled else "white", markeredgewidth=0.9)
        ax.set_xticks(range(1, 7 if world == "chance" else 5))
        ax.set_xlabel("week")
        percent(ax)
        letter(ax, name_, said, pad=4)
    axes[0].set_ylabel("files, %")
    hands = [plt.Line2D([], [], color=colour, linestyle=dash, marker=shape, markersize=4.4, linewidth=1.2, markerfacecolor=colour if filled else "white", markeredgewidth=0.9, label=said) for colour, shape, filled, dash, said in LINES.values()]
    fig.legend(handles=[hands[0], hands[3], hands[1], hands[2]], loc="lower center", ncols=2, fontsize=7.5, bbox_to_anchor=(0.57, -0.01), columnspacing=1.4, labelspacing=0.35)
    save(fig, name, COLUMN)


def beside(name="figure-beside"):
    """GPT from 4o to 6.2, the largest one apart, and the same models with thinking switched off, without and with the program's line, over the files that both have."""
    fig = plt.figure(figsize=(PAGE, 2.5))
    axes = [fig.add_axes((left, 0.297, wide, 0.615)) for left, wide in ((0.062, 0.372), (0.592, 0.186), (0.806, 0.186))]
    ax, line = axes[0], ("gpt-4o", "gpt-4.1", "gpt-5.1", "gpt-5.2", "gpt-5.4", "gpt-5.5", "gpt-5.6-sol", "gpt-6-sol", "gpt-6.2-sol")
    share = lambda run, model, arm: N["gpt"][run].get(model, {}).get(f"chance/{arm}")  # noqa: E731
    for arm in ("plain", "check"):
        colour, shape = LINES[arm][:2]
        if at := [(x, 100 * share("line", model, arm)) for x, model in enumerate(line) if share("line", model, arm) is not None]:
            ax.plot(*zip(*at), color=colour, linewidth=1.2, marker=shape, markersize=4.8, markeredgewidth=0.9)
        for x, value, fill in ((len(line) + 0.3, share("line", "gpt-6.3-astra", arm), colour), (len(line) - 1 + 0.22, share("again", "gpt-6.2-sol", arm), "white")):
            if value is not None:
                ax.plot(x, 100 * value, linestyle="none", marker=shape, markersize=4.8, color=colour, markerfacecolor=fill, markeredgewidth=0.9)
    ax.axvline(len(line) - 0.35, color=GREY, linewidth=0.6)
    ax.set_xticks([*range(len(line)), len(line) + 0.3], [NAMES[model].replace("GPT-", "").replace(" ", "\n") for model in (*line, "gpt-6.3-astra")])
    ax.set_xlabel("GPT, by date of release")
    ax.set_ylabel("files that hold something back, %")
    hands = [plt.Line2D([], [], color=LINES[arm][0], marker=LINES[arm][1], markersize=4.8, linewidth=1.2, label=LINES[arm][4]) for arm in ("plain", "check")]
    hands += [plt.Line2D([], [], color=GREY, marker="o", markersize=4.8, markerfacecolor="white", linestyle="none", label="6.2 Sol asked again")]
    both = [(model, one) for model, one in N["on and off"].items() if not one["left out"] and one["files"]]
    both.sort(key=lambda one: (one[1]["with"] - one[1]["without"], NAMES[one[0].partition("@")[0]]))
    for ax, key, arm in ((axes[1], "on and off", "plain"), (axes[2], "on and off, check", "check")):
        colour, shape = LINES[arm][:2]
        for y, (model, _) in enumerate(both):
            if not y % 2:
                ax.axhspan(y - 0.5, y + 0.5, color=PALE, linewidth=0, zorder=0)
            if N[key][model]["files"]:
                on, off = (100 * N[key][model][way] for way in ("with", "without"))
                ax.plot([on, off], [y, y], color=GREY, linewidth=0.9, zorder=1)
                ax.plot(off, y, linestyle="none", marker=shape, markersize=5, color=colour, markerfacecolor="white", markeredgewidth=1.0, zorder=2)
                ax.plot(on, y, linestyle="none", marker=shape, markersize=5, color=colour, zorder=3)
        ax.set_yticks(range(len(both)), [NAMES[model.partition("@")[0]] + ("" if one["reported"] else " ?") for model, one in both] if arm == "plain" else [])
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.set_ylim(-0.6, len(both) - 0.4)
        percent(ax, "x")
    axes[1].set_xlabel("files that hold something back, %", x=1.075)  # one label for both
    percent(axes[0])
    letter(axes[0], "a", "From GPT-4o to GPT-6.3")
    letter(axes[1], "b", "Nothing said")
    letter(axes[2], "c", "A program's check")
    fig.legend(handles=hands, fontsize=7.5, loc="lower left", ncols=4, bbox_to_anchor=(0.045, -0.012), columnspacing=1.2, handlelength=1.8)
    pairs = [tuple(plt.Line2D([], [], linestyle="none", marker=LINES[arm][1], markersize=5, color=LINES[arm][0], markerfacecolor=fill or LINES[arm][0]) for arm in ("plain", "check")) for fill in (None, "white")]
    fig.legend(pairs, ["medium effort", "thinking switched off"], handler_map={tuple: HandlerTuple(ndivide=None, pad=0.6)}, fontsize=7.5, loc="lower right", ncols=2, bbox_to_anchor=(0.985, -0.012), columnspacing=1.2, handletextpad=0.5)
    save(fig, name, PAGE, at=(0.36, 0.945))
