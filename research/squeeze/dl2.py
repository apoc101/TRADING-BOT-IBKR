import os,json,requests,time,sys,pickle
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
assets=[]
for st in ['active','inactive']:
    r=requests.get('https://paper-api.alpaca.markets/v2/assets',params={'status':st,'asset_class':'us_equity'},headers=H,timeout=60)
    assets+=r.json()
json.dump(assets,open('assets.json','w'))
import re
syms=sorted({a['symbol'] for a in assets if re.fullmatch(r'[A-Z]{1,5}',a['symbol']) and a['exchange'] in ('NYSE','NASDAQ','AMEX','ARCA','BATS') and '/' not in a['symbol'] and '.' not in a['symbol']})
print(len(assets),len(syms),flush=True)
out={}
if os.path.exists('bars.pkl'): out=pickle.load(open('bars.pkl','rb'))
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
        if j%10==0: pickle.dump(out,open('bars.pkl','wb')); print(j,len(chunks),flush=True)
pickle.dump(out,open('bars.pkl','wb')); print('done')
