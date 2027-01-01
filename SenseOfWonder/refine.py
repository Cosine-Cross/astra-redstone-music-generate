"""Audit the v1 monophonic selection against the local recording and independent stems."""
from evidence import *
import csv
rows=list(csv.reader((root/'初稿/逐音表.csv').open(encoding='utf-8-sig')))[1:]
Q=[(int(a[8]),int(a[9]),int(a[5]),next(n for n in range(128) if nm(n)==a[7])) for a in rows if a[6]=='待复核']
assert len(Q)==68
stems=['clean','piano','other','guitar']
E=np.stack([np.load(w/f'detail_{s}.npy') for s in stems])
net=[np.load(w/f'nn_{s}.npz') for s in ('original','original_3','clean','piano')]
O=np.stack([z['reg_onset'][:18600,27:80] for z in net])
F=np.stack([z['frame'][:18600,27:80] for z in net])
B=np.stack([np.load(w/f'bp_{s}.npz')['fr'][:16025,27:80] for s in ('original','clean','piano','other')])
def ev(i,j):
    a=round(i*step*200);b=round(j*step*200)
    v=E[:,a+3:min(b+2,a+32)].mean(1)
    sal,amp,fund=v.transpose(2,0,1)
    power=(amp*7).clip(0,1.4)+sal/8
    bp=B[:,round(a*.430664)+1:round(min(b,a+32)*.430664)+1].mean(1)
    onset=O[:,a//2-2:a//2+4].max(1)
    fr=F[:,a//2+1:min(b,a+32)//2+1].mean(1)
    hit=(.58*onset.max(0)+.42*onset.mean(0))
    frame=(fr.max(0)+fr.mean(0))*.5
    weight=.45*power[0]+.55*power.max(0)+.7*bp.max(0)+.38*frame+.66*hit
    weight[:7]=0
    return np.stack([weight,fund.max(0),sal.max(0),bp.max(0),frame,hit])
if __name__=='__main__':
    for no,(i,j,n,m) in enumerate(Q,1):
        a=ev(i,j)
        top=a[0].argsort()[::-1][:3]+48
        print(f'{no} {i//32+1}.{i%32}',*['%d:%d/%d'%(p,round(10*a[0,p-48]),round(10*a[5,p-48])) for p in dict.fromkeys([n,m,*top[:2]])])
