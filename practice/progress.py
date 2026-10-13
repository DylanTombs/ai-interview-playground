"""Progress across graded sessions: averages, trend per rubric axis, and a chart.

Usage: python -m practice.progress            (table in the terminal)
       python -m practice.progress --chart    (also writes sessions/progress.png)
"""
import argparse
import json
from pathlib import Path

from practice.grader import AXES, SCORES

CHART = SCORES.parent / "progress.png"
COLOURS = ("#257de0", "#f47230", "#00b894", "#6a4ce2")  # fixed order, one per axis
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def load_scores(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def summarise(rows):
    if not rows:
        return {"sessions": 0, "passed": 0, "average": {}, "trend": {}}
    return {
        "sessions": len(rows),
        "passed": sum(r["passed"] for r in rows),
        "average": {a: sum(r["scores"][a] for r in rows) / len(rows) for a in AXES},
        "trend": {a: rows[-1]["scores"][a] - rows[0]["scores"][a] for a in AXES},
    }


def chart(rows, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(AXES), figsize=(12, 3), sharey=True, dpi=150)
    xs = list(range(1, len(rows) + 1))
    for ax, axis, colour in zip(axes, AXES, COLOURS):
        ax.plot(xs, [r["scores"][axis] for r in rows], color=colour, linewidth=2, marker="o", markersize=5)
        ax.axhline(3, color=MUTED, linewidth=1, linestyle="--")
        ax.set_title(axis, loc="left", color=TEXT, fontsize=11, fontweight="semibold")
        ax.set_ylim(0.5, 4.5)
        ax.set_yticks([1, 2, 3, 4])
        ax.set_xlabel("session", color=MUTED)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.tick_params(colors=MUTED, length=0)
    axes[0].annotate("pass bar", (xs[0], 3), xytext=(2, 4), textcoords="offset points", color=MUTED, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, facecolor="white")
    print(f"saved {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--chart", action="store_true")
    args = p.parse_args()
    rows = load_scores(SCORES)
    if not rows:
        print("No graded sessions yet. Finish one with scripts/end_session.sh and choose to grade it.")
        return
    s = summarise(rows)
    print(f"{s['sessions']} sessions, {s['passed']} passed\n")
    print(f"  {'axis':<16} {'avg':>5} {'first->last':>12}")
    for a in AXES:
        print(f"  {a:<16} {s['average'][a]:5.2f} {s['trend'][a]:+12d}")
    if args.chart:
        chart(rows, CHART)


if __name__ == "__main__":
    main()
