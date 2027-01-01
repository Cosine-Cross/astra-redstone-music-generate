"""Source-checked third edition. Each 32nd = three units here.
Grid offsets are local to the bar. T groups subdivide 1/8 or 1/4 into thirds.
Every change corresponds to a local stereo or stem observation."""
from refine import *
from revision import timing,table
from export import encode
import mido,json,xml.etree.ElementTree as ET
r2=list(csv.reader((root/'二版/逐音表.csv').open(encoding='utf-8-sig')))[1:]
old={int(r[8]):int(r[5]) for r in r2}
questions=[(int(r[8]),int(r[9]),int(r[5]),next(n for n in range(128) if nm(n)==r[7])) for r in r2 if r[6]=='待复核']
assert len(questions)==106
X=np.load(w/'attacks.npz')
V=np.stack([X[s] for s in X])
# 32nd slots: 0 absorbs the attack into the preceding note. -1 = rest.
P={
8:'4:72 8:0 12:72 14:89 16:72 24:72 28:72',
9:'8:72 18:87',16:'12:0 16:0 18:70',18:'10:65',
27:'12:0 16:0',28:'0:78 4:0 8:0 10:0 12:81 14:0 16:78 22:0 24:0',
29:'0:71 4:0 6:0 8:0 24:78 28:0',
32:'4:74 8:64',
40:'4:72 8:69 12:81',41:'0:69 4:89 8:69 12:81 26:84',
42:'4:67 8:67 12:72 14:74 16:79 18:86 20:0 24:91 26:89 28:0 30:91',
43:'4:84 6:0 8:81 10:79 12:77 14:0 16:74 18:72 20:0 22:69 24:67 26:65 28:0 30:72',
44:'16:0',61:'4:84 12:77 14:82 18:68',69:'16:80 20:72',
73:'12:72 14:88 18:82 20:0 26:0 28:64',75:'2:0',
76:'1:0',78:'24:84',79:'2:0 16:84 18:0',
84:'0:72 4:67 8:75 16:0 18:0 28:70',
86:'4:82 8:79 24:84 26:0 30:89',
87:'8:79 16:89 20:84 22:87 24:86 26:87 28:89',
88:'0:91 2:0 4:91 6:92 24:75 25:0',
89:'0:86 4:89 6:94 8:89 10:91 12:89 14:87 16:86 18:87 20:89 22:84 24:86 26:87 28:89',
97:'16:74 17:0 20:71',
102:'8:74 28:74',
104:'0:79 28:79',105:'0:0 18:77',
108:'16:65 26:65',111:'28:63',112:'6:80 8:0',
114:'22:77 25:85 26:86 28:79',118:'25:72 27:0',
119:'24:72 26:74 30:77',121:'22:68 24:0 26:80',
122:'14:0 20:0 24:79',123:'28:0',124:'2:79 12:67',125:'24:0',
128:'0:91 2:92 6:95 8:89 10:99 12:95 14:91 16:86 18:87 20:89 22:84 24:87 28:74',
130:'0:86'}
# Start (32nd), length (32nds), pitches
T={11:[(0,4,[82,80,75]),(4,4,[70,63,None]),(8,4,[82,80,77]),(12,4,[72,70,63])],
38:[(8,8,[67,72,74]),(16,8,[79,84,86]),(24,8,[89,86,84])],
39:[(0,8,[82,81,77]),(8,8,[74,72,70]),(20,4,[67,62,None]),(24,8,[79,81,82])],
94:[(8,8,[62,62,63])],
96:[(12,4,[72,77,80])],
100:[(0,4,[72,80,82])],
114:[(0,8,[68,67,71])],
127:[(0,4,[79,None,74]),(4,4,[89,87,83]),(8,4,[None,None,86]),(12,4,[None,96,91]),(16,4,[84,None,89]),(20,4,[None,94,95]),(24,8,[96,98,None])],
129:[(8,4,[71,None,74]),(12,4,[79,84,86]),(16,4,[80,None,95]),(20,4,[89,91,86]),(24,4,[79,83,None]),(28,4,[77,74,67])]}
P[129]='4:67'
def select():
    events={3*int(r[9]):-1 for r in r2}
    events.update({3*i:p for i,p in old.items()})
    groups={}
    for b,edits in P.items():
        for pair in edits.split():
            offset,n=map(int,pair.split(':'))
            i=(b-1)*96+offset*3
            if n:events[i]=n
            else:events.pop(i,None)
    for b,groupspec in T.items():
        for offset,L,seq in groupspec:
            i=(b-1)*96+3*offset
            for x in range(i,i+3*L):events.pop(x,None)
            groups[i]=L
            for k,n in enumerate(seq):
                if n:events[i+k*L]=n
    points=sorted(events)
    ns=[(i,j,events[i]) for i,j in zip(points,points[1:]) if events[i]>0]
    return ns,groups
