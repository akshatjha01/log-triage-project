"""EXP 2 - Data quality report: missing values, duplicates, outliers (IQR) + charts."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd

def report(raw):
    miss, dups = raw.isnull().sum(), int(raw.duplicated(["ts", "source", "host", "user", "src_ip", "label"]).sum())
    hourly = raw.dropna(subset=["ts"]).assign(h=lambda d: d.ts.dt.floor("h")).groupby(["src_ip", "h"]).size()
    q1, q3 = hourly.quantile([.25, .75]); out = hourly[hourly > q3 + 1.5 * (q3 - q1)]
    print(f"  missing={dict(miss[miss > 0])} duplicates={dups} outlier IP-hours={len(out)}")
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    miss.plot.bar(ax=ax[0], color="#2F5496", title="Missing values per column")
    ax[1].boxplot(hourly.values, vert=False); ax[1].set_title("Events per IP per hour (outliers)")
    fig.tight_layout(); fig.savefig("output/data_quality.png"); plt.close(fig)
    return dict(missing=int(miss.sum()), duplicates=dups, outliers=len(out))
