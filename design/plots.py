"""Publication plots for the design audit. All charts use the common-price profile."""

from statistics import mean
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_cards(out, rows, factions):
    for faction in factions:
        cards = [
            r for r in rows if r["profile"] == "common" and r["faction"] == faction
        ]
        fig, ax = plt.subplots(figsize=(7.5, 4.4), layout="constrained")
        tiers = sorted({r["supply"] for r in cards})
        grouped = [[r for r in cards if r["supply"] == tier] for tier in tiers]
        ax.plot(
            tiers,
            [rs[0]["budget"] for rs in grouped],
            label="Proposed budget",
            color="#9b4127",
        )
        ax.plot(
            tiers,
            [mean(r["used"] for r in rs) for rs in grouped],
            "--",
            label="Current tier mean",
            color="#43726d",
        )
        for tier, group in zip(tiers, grouped):
            for i, r in enumerate(sorted(group, key=lambda r: r["used"])):
                x = tier + (i - (len(group) - 1) / 2) * 0.08
                ax.scatter(x, r["used"], c="#233a56", s=19)
                ax.annotate(
                    str(r["id"]),
                    (x, r["used"]),
                    xytext=(1, 5),
                    textcoords="offset points",
                    fontsize=7,
                )
        ax.set(
            title=faction,
            xlabel="Deployment supply (point labels are card IDs)",
            ylabel="Design credits",
            ylim=(0, 72),
            xticks=range(1, 6),
        )
        ax.legend(frameon=False)
        ax.grid(axis="y", alpha=0.18)
        fig.savefig(out / (faction.lower().replace(" ", "-") + ".png"), dpi=160)
        plt.close(fig)


def plot_realised(out, factions):
    import csv

    rows = [
        r
        for r in csv.DictReader((out / "faction-power-curves.csv").open())
        if r["split"] == "confirmation"
    ]
    chosen = next(r["profile"] for r in rows if r["profile"] != "baseline")
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.4), sharex=True, layout="constrained")
    for ax, field, title in zip(
        axes.flat,
        ("effective", "net_income", "score", "active_side_observations"),
        (
            "Effective board credits",
            "Net income at turn start",
            "Eventual score among survivors",
            "Sides still observed",
        ),
    ):
        for faction in factions:
            subset = [
                r for r in rows if r["faction"] == faction and r["profile"] == chosen
            ]
            subset.sort(key=lambda r: int(r["round"]))
            ax.plot(
                [int(r["round"]) for r in subset],
                [float(r[field]) for r in subset],
                label=faction,
            )
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.18)
    for ax in axes[1]:
        ax.set_xlabel("Round")
    fig.legend(
        *axes.flat[0].get_legend_handles_labels(),
        loc="outside lower center",
        ncol=2,
        frameon=False,
    )
    fig.savefig(out / "realised-curves.png", dpi=160)
    plt.close(fig)
