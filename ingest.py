"""EXP 1 - Data ingestion: read many CSVs, validate, merge, save."""
import glob, os, pandas as pd

def merge_csvs(pattern, required):
    frames = []
    for f in sorted(glob.glob(pattern)):
        d = pd.read_csv(f)
        if d.empty or not set(required) <= set(d.columns):
            print(f"  skipped (empty / bad columns): {f}"); continue
        print(f"  read {os.path.basename(f)}: {d.shape}"); frames.append(d)
    out = pd.concat(frames, ignore_index=True)
    os.makedirs("output", exist_ok=True)
    out.to_csv(f"output/{os.path.basename(pattern).split('_')[0]}_merged.csv", index=False)
    return out
