import pickle, time, pandas as pd, yfinance as yf
from tradebot.data import yahoo
AI = """NVDA AMD AVGO MU MRVL TSM ARM ASML AMAT LRCX KLAC QCOM INTC ON MPWR TER ALAB CRDO
SMCI DELL HPE ANET CSCO CIEN COHR LITE CLS PSTG NTAP STX WDC SNDK
VRT ETN GEV CEG VST TLN NRG BE OKLO PWR EME
CRWV NBIS IREN CIFR APLD CORZ WULF ORCL EQIX DLR""".split()
sp = list(yahoo.sectors().index)
syms = sorted(set(AI) | set(sp) | {"SPY","QQQ","SMH"})
frames = {f: [] for f in yahoo.FIELDS}
for i in range(0, len(syms), 40):
    chunk = syms[i:i+40]
    for a in range(4):
        try:
            df = yf.download(chunk, period="60d", interval="15m", auto_adjust=True, progress=False, threads=True, group_by="column"); break
        except Exception as e:
            time.sleep(5*(a+1))
    else: continue
    for f in yahoo.FIELDS: frames[f].append(df[f].dropna(axis=1, how="all"))
    print(i, df["Close"].dropna(axis=1,how="all").shape, flush=True); time.sleep(1)
out = {f: pd.concat(frames[f], axis=1).sort_index() for f in yahoo.FIELDS}
pickle.dump({"data": out, "ai": AI}, open("data/cache/intraday15.pkl", "wb"))
c = out["Close"]; print(c.shape, c.index[0], c.index[-1], [s for s in AI if s not in c.columns])
