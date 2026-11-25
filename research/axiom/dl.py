import os, requests, json, time
H={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY']}
url='https://data.alpaca.markets/v2/stocks/QQQ/bars'
out=[]; tok=None
while True:
    p=dict(timeframe='5Min',feed='sip',adjustment='raw',sort='asc',limit=10000,start='2016-01-01T00:00:00Z',end='2026-11-25T00:00:00Z')
    if tok: p['page_token']=tok
    for a in range(5):
        r=requests.get(url,headers=H,params=p,timeout=60)
        if r.status_code==200: break
        print(r.status_code,r.text[:200]); time.sleep(5)
    j=r.json(); out+=j.get('bars') or []
    tok=j.get('next_page_token')
    if not tok: break
print(len(out), out[0]['t'], out[-1]['t'])
json.dump(out,open('qqq_5m_raw.json','w'))
