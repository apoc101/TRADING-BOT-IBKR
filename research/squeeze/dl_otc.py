import os,json,requests,time,sys,pickle
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
assets=[]
assets=json.load(open('assets.json'))
import re
syms=sorted({a['symbol'] for a in assets if re.fullmatch(r'[A-Z]{1,4}',a['symbol']) and a['exchange']=='OTC'})
print(len(assets),len(syms),flush=True)
out={}
if os.path.exists('bars_otc.pkl'): out=pickle.load(open('bars_otc.pkl','rb'))
todo=[s for s in syms if s not in out]
B=100
from concurrent.futures import ThreadPoolExecutor
def fetch(chunk):
    tok=None; got={s:[] for s in chunk}
    while True:
        p={'symbols':','.join(chunk),'timeframe':'1Day','start':'2016-01-01','end':'2026-12-01T21:00:00Z','adjustment':'all','feed':'sip','limit':10000}
        if tok: p['page_token']=tok
        d={}
        for k in range(8):
            try:
                r=requests.get('https://data.alpaca.markets/v2/stocks/bars',params=p,headers=H,timeout=60)
                if r.status_code==429: time.sleep(5); continue
                d=r.json(); break
            except Exception: time.sleep(3)
        for s,b in (d.get('bars') or {}).items():
            got[s]+=[(x['t'][:10],x['o'],x['h'],x['l'],x['c'],x['v']) for x in b]
        tok=d.get('next_page_token')
        if not tok: break
    return got
chunks=[todo[i:i+B] for i in range(0,len(todo),B)]
with ThreadPoolExecutor(6) as ex:
    for j,g in enumerate(ex.map(fetch,chunks)):
        out.update(g)
        if j%10==0: pickle.dump(out,open('bars_otc.pkl','wb')); print(j,len(chunks),flush=True)
pickle.dump(out,open('bars_otc.pkl','wb')); print('done')
