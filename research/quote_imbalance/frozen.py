"""Frozen candidates from the 16 Dec 2026 scan; thresholds fixed on 9-11 Dec. Run forward.py on later sessions only."""
CANDS=[
 dict(id='C1',desc='short top-gainer after a hard 60-min pullback',feat='ret_60',tail='low',seg='seg_gain',band=(0,50),H=15,side=-1),
 dict(id='C2',desc='short top-gainer outrunning SPY over 15 min',feat='rel_15',tail='high',seg='seg_gain',band=(0,50),H=30,side=-1),
 dict(id='C3',desc='short news name far above its open',feat='ret_open',tail='high',seg='seg_news',band=(0,50),H=15,side=-1),
 dict(id='C4',desc='long on heavy 5-min buying pressure (OFI)',feat='ofi5',tail='high',seg='seg_all',band=(50,150),H=15,side=1),
 dict(id='C5',desc='long top-loser when its spread widens',feat='sprrel',tail='high',seg='seg_lose',band=(50,150),H=60,side=1),
 dict(id='C6',desc='long news name breaking its day high',feat='dayhi_break',tail='high',seg='seg_news',band=(50,150),H=30,side=1),
 dict(id='C7',desc='long news name breaking its day high on 2x volume',feat='dayhi_break_vol',tail='high',seg='seg_news',band=(50,150),H=30,side=1),
]
