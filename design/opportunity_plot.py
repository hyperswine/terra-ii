"""Plot the outcomes after each card type's first passed deployment in a match."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def plot(folder):
    with (folder/"cards.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    fig,axes=plt.subplots(2,2,figsize=(14,11),layout="constrained")
    for ax,faction in zip(axes.flat, dict.fromkeys(r["faction"] for r in rows)):
        group=[r for r in rows if r["faction"]==faction and int(r["passed"])]
        group.sort(key=lambda r:int(r["unplayed_at_end"])/int(r["passed"]))
        names=[r["card"] for r in group]
        left=[0.0]*len(group)
        for col,label,color in [
            ("same_turn","Same turn","#276a74"),("next_two","Next two own turns","#63a595"),
            ("later","Later","#e4bc75"),("unplayed_at_end","Never called afterward","#bc776a")]:
            values=[int(r[col])/int(r["passed"]) for r in group]
            ax.barh(names,values,left=left,label=label,color=color)
            left=[a+b for a,b in zip(left,values)]
        ax.set_title(faction,loc="left")
        ax.tick_params(axis="y",labelsize=8)
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.set_xlim(0,1)
    fig.suptitle("When a legal deployment was passed, when was that card type called?",fontsize=17)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="outside lower center",ncols=4)
    fig.savefig(folder/"passed-cards.png",dpi=140)
    plt.close(fig)


if __name__=="__main__":
    plot(Path(__file__).resolve().parents[1]/"evidence/card-opportunities-v1")
