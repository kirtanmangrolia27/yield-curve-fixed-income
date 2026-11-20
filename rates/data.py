"""US Treasury constant-maturity par yields from FRED (no API key)."""
import io
from pathlib import Path
import pandas as pd
import requests

SERIES = {"DGS1MO": 1/12, "DGS3MO": 0.25, "DGS6MO": 0.5, "DGS1": 1, "DGS2": 2, "DGS3": 3, "DGS5": 5,
          "DGS7": 7, "DGS10": 10, "DGS20": 20, "DGS30": 30}
CACHE = Path(__file__).resolve().parent.parent / "data"
CACHE.mkdir(exist_ok=True)


def treasury_curve_history(start="2000-01-01", refresh=False) -> pd.DataFrame:
    path = CACHE / "ust_par_yields.csv"
    if refresh or not path.exists():
        cols = []
        for s in SERIES:
            txt = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd={start}", timeout=60).text
            d = pd.read_csv(io.StringIO(txt), index_col=0, parse_dates=True)
            cols.append(pd.to_numeric(d.iloc[:, 0], errors="coerce").rename(SERIES[s]))
        pd.concat(cols, axis=1).to_csv(path)
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    df.columns = [float(c) for c in df.columns]
    return df / 100
