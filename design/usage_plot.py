"""Plot owning-side game coverage from the opening study's per-card CSV."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def plot(source, target):
    with source.open() as handle:
        cards = list(csv.DictReader(handle))
    fig, axes = plt.subplots(2, 2, figsize=(14, 12), sharex=True, layout="constrained")
    for axis, faction in zip(
        axes.flat, dict.fromkeys(c["faction"] for c in cards), strict=True
    ):
        rows = sorted(
            (c for c in cards if c["faction"] == faction),
            key=lambda c: int(c["deployed"]),
        )
        for column, label, color, marker in [
            ("drawn", "Drawn", "#9b978e", "|"),
            ("legal", "Legal deployment", "#c07421", "x"),
            ("deployed", "Deployed", "#157a80", "o"),
            ("acted", "Acted", "#343258", "."),
        ]:
            axis.scatter(
                [int(r[column]) / int(r["eligible_games"]) for r in rows],
                range(len(rows)),
                label=label,
                color=color,
                marker=marker,
                s=38,
            )
        axis.set_yticks(
            range(len(rows)),
            [
                r["name"] + (" *" if r["supply"] == "5" and r["kind"] == "0" else "")
                for r in rows
            ],
            fontsize=8,
        )
        axis.set_title(faction)
        axis.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        axis.set_xlim(-0.02, 1)
        axis.grid(axis="x", alpha=0.2)
        axis.tick_params(axis="x", labelbottom=True)
    fig.suptitle(
        "Terra II card usage in live-generalist self-play\nShare of owning-side games   ·   * five-supply combat unit",
        fontsize=16,
    )
    fig.legend(
        *axes.flat[0].get_legend_handles_labels(), loc="outside lower center", ncols=4
    )
    fig.savefig(target, dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    plot(args.source, args.target)
