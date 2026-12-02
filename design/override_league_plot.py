"""Show matched changes in win rate across both historical-league schedules."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from override_league import OUT


def plot():
    fig,ax=plt.subplots(figsize=(9,4.8),layout="constrained")
    labels=["All opponents","Original greedy","Targeting pilot","Targeting champion",
            "Full-action champion","Small neural","Wide neural","RL candidate"]
    for path,label,offset,color in [(OUT,"First run",.12,"#89959c"),(OUT/"confirmation","Confirmation",-.12,"#196575")]:
        with (path/"results.csv").open() as f:
            rows=list(csv.DictReader(f))
        for j,r in enumerate(rows):
            value,lo,hi=[float(r[k])*100 for k in ("delta","low","high")]
            ax.errorbar(value,j+offset,xerr=[[value-lo],[hi-value]],fmt="o",ms=5,lw=1.5,capsize=3,
                        color=color,label=label if j==0 else None)
    ax.axvline(0,color="#888",lw=1)
    ax.set_yticks(range(len(labels)),labels)
    ax.invert_yaxis()
    ax.set_title("Learned lookahead versus Level 2 across the historical league",loc="left")
    ax.set_xlabel("Difference in win rate (percentage points), with paired 95% intervals")
    ax.grid(axis="x",alpha=.2)
    ax.legend(frameon=False)
    fig.savefig(OUT/"league-comparison.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    plot()
