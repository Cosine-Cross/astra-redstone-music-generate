from audit3 import *
import triple_xml
from collections import Counter
def onset(i,n):
    pos=i*step/3
    a=round(pos*200)
    k=n-48
    t=np.arange(a-4,a+5)
    e=E[:,t[:,None]+np.arange(-5,8),k]
    power=e[:,:,:,1]+.006*e[:,:,:,0]
    rise=(power[:,:,6:11].mean(2)-power[:,:,:5].mean(2))
    inc=(rise/(.035+power.max(2))).clip(0,1)
    g=.45*inc[0]+.55*inc.max(0)
    o=O[:,t//2,k].mean(0)
    score=g+.48*o-.012*(t-a)**2
    u=score.argmax()
    offset=np.clip((t[u]-.5)/200-pos,-.014,.014) if g[u]>.12 else 0
    return pos+offset,g[u]
def render():
    ns,groups=select()
    triple_xml.write(ns,groups)
    m=mido.MidiFile(ticks_per_beat=960);tr=m.add_track('sense of wonder | 3')
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(178)))
    tr.append(mido.MetaMessage('time_signature',numerator=4,denominator=4))
    tr.append(mido.Message('program_change',program=0))
    t,hits=map(list,zip(*(onset(i,n) for i,j,n in ns)))
    t.append(duration)
    for k in range(1,len(ns)):t[k]=max(t[k-1]+.030,t[k])
    solo=np.zeros(len(au),'f')
    data=[];prev=0; flags={}
    for k,(i,j,n) in enumerate(ns):
        u=t[k];end=min(t[k+1],j*step/3 if k==len(ns)-1 or j<ns[k+1][0] else t[k+1])
        a=round(i/3);b=max(a+1,round(j/3))
        evidence=ev(a,b);q=n-48
        s=round(u*200);e=round(end*200)
        v=E[:,s:e,q,1].max(0)
        peak=float(v[:24].max())
        cut=0
        if len(v)>19:
            while cut<len(v)-11 and v[-1-cut]<max(.012,.15*peak):cut+=1
        if cut>=8:end-=min(cut*.005,.35*(end-u))
        dt=max(.019,end-u-min(.012,(end-u)*.08))
        velocity=round(np.clip(57+31*np.sqrt(min(1,peak/.27))+16*hits[k],58,105))
        tick=round(u*178*16);off=round((u+dt)*178*16)
        assert tick>=prev and off>tick
        tr.append(mido.Message('note_on',note=n,velocity=velocity,time=tick-prev))
        tr.append(mido.Message('note_off',note=n,velocity=0,time=off-tick))
        prev=off
        start=round(u*fs)
        x=np.arange(min(len(au)-start,round((dt+.29)*fs)))/fs
        phase=2*np.pi*x*hz(n)
        sig=sum(c*np.sin(phase*r)*np.exp(-x*r*1.75) for r,c in enumerate([0,1,.36,.135,.052,.031]))
        sig+=.41*np.sin(phase)
        env=(1-np.exp(-x/.0026))*np.exp(-np.maximum(x-dt,0)/.04)
        solo[start:start+len(x)]+=sig*env*(velocity/95)**1.4
        rank=evidence[0].copy();value=rank[q];rank[q]=-1
        other=int(rank.argmax())
        ambiguous=(value<1.48 or (rank[other]>value+.25 and evidence[5,q]<.43)
            or (a in {z[0] for z in Q} and abs(rank[other]-value)<.13 and abs(q-other)>=7))
        p=old.get(i/3)
        flag='待复核' if ambiguous else ('补音或移位' if p is None else '改音' if p!=n else '保留')
        flags[i]=flag
        data.append([i//96+1,round(1+i%96/24,6),round(u,5),round(dt,5),nm(n),n,flag,nm(other+48) if ambiguous else '',i,j])
    tr.append(mido.MetaMessage('end_of_track',time=138*3840-prev))
    m.save(D/'主旋律.mid')
    table('逐音表.csv','小节 拍位 起始秒 时长秒 音名 MIDI 标记 备选音 起点96分格 终点96分格',data)
    report=audit(ns,flags)
    encode(solo,'主旋律独奏')
    ref=au.copy()
    for s in ['drums','bass']:
        ref-=np.memmap(w/(s+'.f32'),'f',mode='r').reshape(-1,2)
    encode(ref,'原声去鼓贝斯')
    encode(np.column_stack([ref.mean(1)*.98,solo*.31]),'左原声右独奏')
    page=(root/'player3.html').read_text(encoding='utf8').replace('__EVENTS__',json.dumps(data,ensure_ascii=False)).replace('__AUDIT__',json.dumps(report,ensure_ascii=False))
    (D/'同步校对.html').write_text(page,encoding='utf8')
    now={i:n for i,j,n in ns};before={i*3:n for i,n in old.items()}
    print(len(ns),len(groups),Counter(r[7] for r in report),Counter(flags.values()),Counter(r[-1] for r in report))
    print(len(now.keys()-before.keys()),len(before.keys()-now.keys()),sum(before[i]!=now[i] for i in before.keys()&now.keys()))
if __name__=='__main__':render()
