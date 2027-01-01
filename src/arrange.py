"""Reproducible master score, with a reference-time column and an independent grid."""
from dataclasses import dataclass,asdict
from itertools import groupby
from collections import defaultdict, Counter
import json, csv
from candidates import *
from bass import bassline
from rhythm import drums
PPQ=3360
@dataclass
class Note:
    t: float
    p: int
    d: float
    v: int
    part: str
    b: int
    u: float
    origin: str
    strength: float=1.
    def __post_init__(self):
        self.t=float(self.t); self.p=int(self.p); self.d=float(self.d); self.v=int(self.v)
        self.b=int(self.b); self.u=float(self.u);self.strength=float(self.strength)
PARTS=['lead','right','left','bass','swell','kick','snare','hat','crash']
CN=dict(zip(PARTS,'主旋律 右手和声 左手钢琴 贝斯 引子 底鼓 军鼓 镲片 强音镲'.split()))
def dynamics(b):
    if b<=8:return .86
    if 51<=b<=58:return .83
    if 59<=b<=66:return .94
    if 121<=b<=129:return .69
    if 130<=b<=137:return .79+.022*(b-130)
    return 1.
def release(env,t,p,cap):
    j=round(t*100)
    o=env['reg_offset'][j+5:j+round(cap*100)+1,p-21]
    f=env['frame'][j+5:j+round(cap*100)+1,p-21]
    peaks=signal.find_peaks(o,height=.27)[0]
    if len(peaks):return min(cap,(peaks[0]+5)/100)
    ends=np.where(f<.105)[0]
    if len(ends) and f[:3].max()>.26:return min(cap,max(.067,(ends[0]+5)/100))
    return cap
def mainline(env):
    l=melody()
    ts,ps,bs,us=map(np.array,zip(*l))
    er=evidence(ts,ps,env)
    lvl=grade(er)
    lr=np.array([nn(v) for v in ['p_left','p_right','p_side','piano_-12','piano_5']])
    parts=[];checks=[]
    for j,(t,p,b,u) in enumerate(l):
        step=l[j+1][0]-t if j+1<len(l) else .32
        at=round(t*100)
        sp=lr[:,at-2:at+4,p-21].max(1)
        val=er['vel'][j]
        lev=er['amp'][j]
        vel=(69+min(26,26*val)+min(15,98*lev)+(4 if (u%4)<.04 else 0))
        if step<.056:vel-=9
        if b==170:vel*=max(.46,1.0-u*.055)
        if 9<=b<=16:vel=95 if u%6==0 else 81
        if b==69:vel=86-u*2
        if b in (51,52,53,54,56,122,123,124,125,126,127,128,129,130,131,132) and u%4>.13:vel*=.83
        d=step*.95
        if step>.168:d=max(.152,min(d,release(env,t,p,min(.57,d))+.015))
        if b==17:d=1.89
        elif 9<=b<=16:d=.191 if u<12 else .22
        elif b==119 and u==14:d=1.36
        elif b==169 and u==14:d=1.22
        elif b==170 and j==len(l)-1:d=.58
        quality=max(er['peak'][j],max(sp))
        issue=''
        if b==170 or (b in [34,103,137] and step<.045):issue='滑奏，时值近似'
        elif b==69:issue='高音颤音，衰减段'
        elif b in (131,133) and min(abs(u-q) for q in [4/3,28/3,40/3])<.05:issue='内声部重叠'
        elif b in range(9,17):issue='柱式和弦上声部'
        elif b==17:issue='低音和弦上声部'
        elif lvl[j]==0:issue='复核重叠声部'
        elif lvl[j]==1 and quality<.65:issue='复核起音'
        parts.append(Note(t,p,d,np.clip(round(dynamics(b)*vel),36,117),'lead',b,u,'edit',quality))
        checks.append([j+1,b,round(u,5),round(t,6),key(p),p,round(d,5),parts[-1].v,round(er['peak'][j],3),round(max(sp[:3]),3),round(er['mix'][j],5),round(er['amp'][j],5),issue])
    return parts,checks
def chords(env,lead):
    ts,ps,qs=get_notes(env,.265)
    lt=np.array([x.t for x in lead]); lp=np.array([x.p for x in lead])
    groups=defaultdict(dict)
    def add(b,u,p,score,src='model'):
        t=bt(b,u)
        if np.any((lp==p)&(abs(t-lt)<.054)):return
        if score>groups[b,u].get(p,[0])[0]:groups[b,u][p]=(score,src)
    for t,p,c in zip(ts,ps,qs):
        if t<bt(1)-.034 or t>=bt(170)-.013:continue
        b,u,at=snap(t,p,False)
        if b<=17 or b==120:continue
        if p<40 or p>101:continue
        if (b==34 and u>11.67) or (b in [103,137] and 7.84<=u<13.82):continue
        if (b==69 and u>0) or (b==57 and u>0):continue
        if b in (51,52,53,54,55,56,121,122,123,124,125,126,127,128,129) and u>0 and not (p<58 and b==55):continue
        if b==50 and 3.06<u<7.9:continue
        if b in [130,131,132,133] and u>.05 and p>=65 and u not in [4,8,12]:continue
        if b==136 and u>5.02 or b==137:continue
        if b<1 or u<0 or u>=16:continue
        c0,c1,c2=c[0],np.mean(c[1:4]),np.mean(c[4:])
        conf=.46*c1+.25*c2+.15*c0+.14*c.max()
        if c1<.28 and c2<.33:continue
        hit=np.where(abs(lt-at)<.047)[0]
        top=lp[hit[0]] if hit.size else None
        if top is not None:
            if p==top:continue
            if abs(p-top)==1 and conf<.73:continue
            if p>top and (p-top!=12 or conf<.5):continue
            if p>top+12:continue
        if p>87 and conf<.54:continue
        if p<50 and conf<.39:continue
        if p>69 and (not hit.size) and conf<.48:continue
        if conf>=.37:add(b,u,p,conf)
    def fixed(b,u,notes):
        for n in notes.split():add(b,u,pitch(n),.96,'edit')
    for b in (1,5):fixed(b,0,'A2 E3')
    for b in (3,7):fixed(b,0,'Bb2 F3')
    for b in (9,10,13,14):
        for u in (0,3,6,9,12):fixed(b,u,'A2 E3 A3 C4 E4')
    for b in (11,12,15,16):
        for u in (0,3,6,9,12):fixed(b,u,'Bb2 F3 Bb3 D4 F4')
    fixed(17,0,'E2 B2 E3')
    for b,ch in {51:'A2 E3 A3 C5 E5',53:'B2 E3 G3 B3 D4',55:'D3 F3 A3',56:'G2 D3 F3 B3',57:'A2 E3 G3 A4',58:'F#2 C#3 A3',59:'F2 C3 E4',61:'E2 B2 E3 B4',63:'Eb2 Bb2 Eb3 G5',65:'D2 A2 D3 F5',67:'E2 B2 D5 G#5',70:'E2 B2 E3 D6',122:'F4 C5 E5',123:'G4 B4',124:'A4 C5 E5',126:'F4 C5 E5',127:'E4 G#4 D5',128:'A4 C5 E5',129:'F#4 C#5 E5',130:'F3 C4 E4 D5',131:'G3 B3 E5',132:'A3 C4 E4 E5',133:'Bb3 D4 F4 E5',134:'B2 A3 B3',135:'E2 D5',136:'A2'}.items():fixed(b,0,ch)
    fixed(18,4,'E4');fixed(18,8,'A4 E5');fixed(18,12,'Bb4 Db5 G5')
    for b in (19,27,87,95):
        for u,ch in [(0,'A4 E5'),(6,'G4 D5'),(10,'F#4 C#5'),(14,'B4')]:fixed(b,u,ch)
    for b in (23,91):
        for u,ch in [(0,'A4 E5'),(6,'C5 G5'),(10,'B4 F#5'),(14,'G4 D5')]:fixed(b,u,ch)
    for b in (31,99):
        for u,ch in [(0,'A4 E5'),(6,'C5 G5'),(10,'D5 A5'),(14,'Eb5 Bb5')]:fixed(b,u,ch)
    # Preserve independently attacked high chords. Skip unconfirmed high harmonics.
    fixed(86,4,'A4 A5')
    fixed(169,8,'Eb6 Bb6');fixed(169,11,'Db6 Ab6');fixed(169,14,'Bb5 F6')
    out=[]
    for (b,u),g in sorted(groups.items()):
        t=bt(b,u)
        for zone,part,maxvoices in [(0,'left',3),(1,'right',3)]:
            nnc=[(q,p,src) for p,(q,src) in g.items() if (p>=60)==zone]
            keep=[]
            for q,p,src in sorted(nnc,reverse=True):
                if src!='edit' and any(abs(p-i)<2 for i in keep):continue
                if src!='edit' and b not in range(51,71) and (p>91 and q<.68):continue
                if len(keep)>=maxvoices and src!='edit':continue
                top=np.where(abs(lt-t)<.029)[0]
                if len(top) and p>lp[top[0]] and src!='edit' and q<.63:continue
                if b in range(122,134) and p>81 and u>0:continue
                keep.append(p)
                voicing=round(dynamics(b)*(51+30*q+(3 if u==0 else 0)-len(keep)*2))
                cap=.31 if zone==1 else .28
                if b<=8:cap=2.66
                if 9<=b<=16:cap=.194
                if b==17:cap=2.05
                if 51<=b<=70 and not u:cap=1.35 if b<67 else .53
                if 122<=b<=133 and not u:cap=1.18
                if b==169 and u==14:cap=1.36
                dur=cap if cap>=1 or 9<=b<=16 else max(.063,release(env,t,p,cap))
                out.append(Note(t,p,dur,voicing,part,b,u,src,q))
    return out
def allnotes():
    env=models()
    lead,checks=mainline(env)
    out=lead+chords(env,lead)
    for t,n,d,v,b,i,k in bassline():
        out.append(Note(t,n,d,v,'bass',b,i,'edit',float(n==k)))
    for t,name,n,d,v,b,i in drums():out.append(Note(t,n,d,v,name,b,i,'transient'))
    for p in [74,76,77,83]:out.append(Note(.50,p,2.07,60,'swell',0,0,'spectrum'))
    group=defaultdict(list);notes=[]
    for x in out:group[x.part,x.p].append(x)
    for key1,z in group.items():
        z.sort(key=lambda e:e.t)
        for j,e in enumerate(z):
            if j+1<len(z):e.d=min(e.d,z[j+1].t-e.t-.003)
            if e.d>.009:notes.append(e)
    notes.sort(key=lambda e:(e.t,PARTS.index(e.part),e.p))
    return notes,checks
def save():
    notes,checks=allnotes()
    (w/'score.json').write_text(json.dumps([asdict(e) for e in notes],indent=0),encoding='utf8')
    scores=D/'02 扒谱'
    scores.mkdir(parents=True,exist_ok=True)
    with (scores/'主旋律逐音校对.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(['序号','小节','小节内十六分位置（0 起）','原曲秒数','音名','MIDI','时值秒','力度','主模型组起音峰值','左右声道及侧声道峰值','原曲基频幅度','钢琴基频幅度','复核备注'])
        wr.writerows(checks)
    print(Counter(x.part for x in notes))
    print(len(notes), min(x.p for x in notes),max(x.p for x in notes))
    print('polyphony',Counter(min(12,len(list(g))) for k,g in groupby(notes,key=lambda x:round(x.t,4))))
def read_notes():
    return [Note(**a) for a in json.loads((w/'score.json').read_text(encoding='utf8'))]
if __name__=='__main__':save()
