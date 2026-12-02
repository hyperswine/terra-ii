"""Plot the held-out deployment and competitive metrics for the finalists."""
import csv

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from deckmix import FACTIONS, OUT


def report():
    with (OUT/"results.csv").open() as f:
        rows=list(csv.DictReader(f))
    fig,axes=plt.subplots(1,3,figsize=(13,3.8),layout="constrained")
    for axis,(metric,title) in zip(axes,[("copies_played_per_draw","Drawn copies deployed"),("heavy_acted","At least one heavy acted"),("score","Match score")]):
        for i,faction in enumerate(FACTIONS):
            r=next(r for r in rows if r["faction"]==faction and r["stage"]==("holdout" if i<2 else "followup"))
            value=float(r[metric])
            base=value-float(r[metric+"_delta"])
            axis.plot([base,value],[i,i],color="#8a9b9d")
            axis.scatter(base,i,color="#596877",marker="|",s=150,label="Original" if not i else None)
            axis.scatter(value,i,color="#177e78",s=32,label="Finalist" if not i else None)
        axis.set_yticks(range(4),["Republic","Empire","Network","HCP"])
        axis.invert_yaxis()
        axis.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        axis.grid(axis="x",alpha=.23)
        axis.set_title(title)
    fig.suptitle("Held-out AI decks against unchanged opponents · 3,072 games per faction and list")
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncols=2)
    fig.savefig(OUT/"holdout.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    report()
