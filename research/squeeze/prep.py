import pickle,numpy as np,re,sys
o=pickle.load(open(sys.argv[1],'rb'))
D={}
for s,b in o.items():
    if len(b)<30: continue
    if len(s)==5 and s[-1] in 'WRUZ': continue
    if s=='TJX': continue
    d=np.array([x[0] for x in b],dtype='datetime64[D]')
    a=np.array([x[1:] for x in b],dtype=float)
    D[s]=(d,a)
pickle.dump(D,open('daily.pkl','wb'))
print(len(D))
