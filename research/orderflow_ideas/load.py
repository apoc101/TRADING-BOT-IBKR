import pandas as pd, glob, numpy as np
def load(kind):
    fs=sorted(glob.glob(f"/tmp/of/data/{kind}/*.parquet"))
    d=pd.concat([pd.read_parquet(f) for f in fs],ignore_index=True)
    d['ts']=pd.to_datetime(d['bar'],utc=True).dt.tz_convert('America/New_York')
    d['tod']=d.ts.dt.hour*60+d.ts.dt.minute
    return d
