"""Edition 2: retain the previous selection except at reviewed positions."""
from refine import *
from phrases import CHECKS,PATCH,REST,REPLACE
from export import write_xml,encode
import mido,json,hashlib
assert len(Q)==len(CHECKS)==68
assert (w/'source.sha256').read_text().strip().lower()=='2228bcf912e372c2fb9d31ffb2f34825f08b43f5ee054eff330b55e9d8e4db9c'
def outline():
    old={int(r[8]):int(r[5]) for r in rows}
    events={int(r[9]):0 for r in rows}
    events.update(old)
    for (i,j,n,m),(pick,_) in zip(Q,CHECKS):
        if pick:events[i]=pick
        else:events.pop(i)
    for b,edit in PATCH.items():
        for x in edit.split():
            offset,n=map(int,x.split(':'))
            i=(b-1)*32+offset
            if not n and (b,offset) not in REST:events.pop(i,None)
            else:events[i]=n
    for b,edit in REPLACE.items():
        first=(b-1)*32
        for i in range(first,first+32):events.pop(i,None)
        for x in edit.split():
            offset,n=map(int,x.split(':'))
            events[first+offset]=n
    out=[]
    for i,j in zip(sorted(events),sorted(events)[1:]):
        if events[i]:out.append([i,j,events[i]])
    return old,out
def timing(i,j,n):
    # Compare the local attack to the preceding tail. Evaluate original-time
    # samples on both sides of a 32nd cell, including off-grid playing.
    k=n-48; a=round(i*step*200)
    t=np.arange(a-5,a+7)
    e=E[:,t[:,None]+np.arange(-5,8),k]
    power=e[:,:,:,1]+.006*e[:,:,:,0]
    grad=power[:,:,6:11].mean(2)-power[:,:,:5].mean(2)
    new=(grad/(.035+power.max(2))).clip(0,1)
    inc=new[0]*.5+.5*new.max(0)
    p=O[:,t//2,k].mean(0)
    # Note centre versus onset: symmetric Hann window straddles the attack.
    z=1.4*inc+.43*p-.011*(t-a)**2
    best=z.argmax()
    ts=(t[best]-.5)/200
    attack=ts if inc[best]>.13 else i*step
    return float(np.clip(attack,i*step-.017,i*step+.020)),float(inc[best])
def table(name,header,data):
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
        c=csv.writer(f);c.writerow(header.split());c.writerows(data)
def render():
    old,ns=outline()
    m=mido.MidiFile(ticks_per_beat=960);tr=m.add_track('sense of wonder | 2')
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(178)))
    tr.append(mido.MetaMessage('time_signature',numerator=4,denominator=4))
    tr.append(mido.Message('program_change',program=0))
    t,hits=map(list,zip(*(timing(*r) for r in ns)))
    t.append(duration)
    for k in range(1,len(ns)):
        t[k]=max(t[k-1]+.03,t[k])
    solo=np.zeros(len(au),'f')
    data=[];prev=0
    audited={r[0] for r in Q}
    for k,(i,j,n) in enumerate(ns):
        u=t[k];end=min(t[k+1],j*step if k==len(ns)-1 or j<ns[k+1][0] else t[k+1])
        evidence=ev(i,j);q=n-48
        s=round(u*200);e=round(end*200)
        v=E[:,s:e,q,1].max(0)
        peak=float(v[:24].max())
        # Gate genuinely separated attacks while keeping quick adjacent notes legato.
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
        sig=sum(a*np.sin(phase*r)*np.exp(-x*r*1.75) for r,a in enumerate([0,1,.36,.135,.052,.031]))
        sig+=.41*np.sin(phase)
        env=(1-np.exp(-x/.0026))*np.exp(-np.maximum(x-dt,0)/.04)
        solo[start:start+len(x)]+=sig*env*(velocity/95)**1.4
        rank=evidence[0].copy();value=rank[q];rank[q]=-1
        other=int(rank.argmax())
        # Keep suspect labels on *new* decisions too, even after manual edits.
        ambiguous=(value<1.48 or (rank[other]>value+.25 and evidence[5,q]<.43)
            or (i in audited and abs(rank[other]-value)<.13 and abs(q-other)>=7))
        flag='待复核' if ambiguous else ('补音' if i not in old else '改音' if old[i]!=n else '逐音复核' if i in audited else '保留')
        data.append([i//32+1,1+i%32/8,round(u,5),round(dt,5),nm(n),n,flag,nm(other+48) if ambiguous else '',i,j])
    tr.append(mido.MetaMessage('end_of_track',time=4416*120-prev))
    m.save(D/'主旋律.mid')
    table('逐音表.csv','小节 拍位 起始秒 时长秒 音名 MIDI 标记 备选音 起点32分格 终点32分格',data)
    write_xml(ns)
    encode(solo,'主旋律独奏')
    ref=au.copy()
    for s in ['drums','bass']:
        ref-=np.memmap(w/(s+'.f32'),'f',mode='r').reshape(-1,2)
    encode(ref,'原声去鼓贝斯')
    encode(np.column_stack([ref.mean(1)*.98,solo*.31]),'左原声右独奏')
    audit=[]
    new={r[8]:r for r in data}
    for no,((i,j,n,m1),(pick,why)) in enumerate(zip(Q,CHECKS),1):
        line=next(r for r in data if r[8]<=i<r[9])
        assert not pick or line[5]==pick,(no,pick,line)
        a=ev(i,j)
        action='合并' if not pick else '改音' if n!=pick else '保留音高'
        audit.append([no,i//32+1,1+i%32/8,round(i*step,4),nm(n),nm(m1),nm(line[5]),action,why,
            *[round(float(a[0,k-48]),3) for k in [n,m1,line[5]]],line[6]])
    table('初稿68处复核.csv','序号 小节 拍位 网格秒 初稿 旧备选 二版所在音 处置 依据 初稿支持分 备选支持分 二版支持分 二版所在音标记',audit)
    page=(root/'player.html').read_text(encoding='utf8').replace('__EVENTS__',json.dumps(data,ensure_ascii=False)).replace('__AUDIT__',json.dumps(audit,ensure_ascii=False))
    (D/'同步校对.html').write_text(page,encoding='utf8')
    from collections import Counter
    print(len(ns),Counter(x[7] for x in audit),Counter(x[6] for x in data))
    print('added',len(new.keys()-old.keys()),'removed',len(old.keys()-new.keys()),'pitch',sum(old[i]!=new[i][5] for i in new.keys()&old.keys()))
if __name__=='__main__':render()
