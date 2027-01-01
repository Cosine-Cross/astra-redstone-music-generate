"""Fourth pass. Every track selects events from local source evidence."""
from voices import *
from revision import table
# Numbered by the previous edition, 0 means tie into the preceding event.
edits={2:63,3:71,4:0,5:0,6:0,8:81,12:0,14:0,22:79,24:0,25:75,
       33:63,39:98,40:79,49:67,51:65,57:91,65:67,69:79}
# These remain competing interpretations, not verified solo notes.
uncertain={1,2,8,12,14,15,16,19,20,22,24,25,29,32,33,35,38,39,40,43,44,47,49,51,57,65,67,68,69}
def group(k):
    for bound,reason in [
      (1,'高音有钢琴键击，C 同时出现在和弦与低音'),
      (2,'降 E 的下八度在弦乐中连续，未测到独立高音起音'),
      (6,'B 在弦乐层跨拍持续，其他上方峰没有独立键击，保留内声部活动'),
      (7,'钢琴 D 起音单独出现，低 E 为和弦底音'),
      (10,'分开钢琴和弦的延音与上方弦乐应答'),
      (16,'钢琴 G 重击时，弦乐 D 持续，按高声部实际换音位置处理'),
      (19,'下降音阶与低声部和弦重叠，依连续音区判断'),
      (21,'上方短音和下层伴奏在不同分轨出现'),
      (25,'副旋律分轨中 G 和降 B 有独立峰，随后降 E 提前进入'),
      (26,'F 在拨弦层有独立起音，低 G 来自另一层'),
      (29,'上方连续旋律与同时击键的钢琴内声部分开'),
      (30,'八度 F 齐奏，低音交给钢琴层'),
      (33,'分解钢琴音型与持续弦乐分开，按实际键击选音'),
      (37,'区分高音旋律、低八度及同拍的钢琴和弦'),
      (40,'快速分解和弦上方根据钢琴起音峰选音，保留低声部'),
      (41,'D 的分轨强度高于钢琴持续 G'),
      (48,'回转音型在弦乐层可见，低八度及和弦交给伴奏'),
      (53,'对比弦乐基频与钢琴同步重击，区分 G 和 F 的八度'),
      (56,'弦乐持续高音与低音层分离'),
      (57,'滑入音之后的钢琴高 G 有独立键击，低 G 在副旋律层'),
      (60,'弦乐换音与下方分解和弦分别保留'),
      (64,'延续上方弦乐音区，下声部有独立起音'),
      (65,'高音峰与低 G 叠加，按低声部进入点衔接'),
      (70,'钢琴快速分解和弦与弦乐长音分层，依据键击和前后音区'),
      (71,'弦乐高 D 长音独立于持续低 G')]:
        if k<=bound:return reason
def mainline():
    patch={q[0]:edits[k] for k,q in enumerate(q4,1) if k in edits}
    timeline={int(r[9]):-1 for r in r3}
    timeline.update({int(r[8]):int(r[5]) for r in r3})
    for i,n in patch.items():
        if n:timeline[i]=n
        else:timeline.pop(i)
    # The E-flat starts at the change in the guitar/keyboard stem.
    timeline.pop(60*96+48,None)
    # The last G in bar 104 is a short lower-octave response to A-flat.
    timeline[103*96+84]=79
    ks=sorted(timeline)
    return [[i,j,timeline[i],87] for i,j in zip(ks,ks[1:]) if timeline[i]>0]
def drumfix(notes):
    x=stem('drums').mean(1)
    z=np.lib.stride_tricks.sliding_window_view(np.pad(x,(0,4096)),3072)
    p=np.arange(0,END,3)
    a=np.abs(fft.rfft(z[np.rint(p*unit*fs).astype(int)]*np.hanning(3072).astype('f'),4096,workers=4))
    idx=np.searchsorted(fft.rfftfreq(4096,1/fs),[30,110,160,250,450,1300,4500,9500])
    v=np.sqrt(np.add.reduceat(a**2,idx,axis=1));v/=np.quantile(v,.98,axis=0)
    out=[]
    for i,j,n,vol in notes:
        if i<2:continue
        k=round(i/3)
        if n==36:
            # The 110-160Hz pitch sweep precedes the sub-bass by up to 42 ms.
            q=k-1 if v[k-1,1]+v[k-1,2]>v[k,1]+v[k,2] and v[k-1,1]>.20 else k
            if v[q,0]<.18 and v[q,1]<.25:continue
            i=q*3
        if n==38:
            if v[k,3]<.37 or v[k,4]<.27:continue
        if n==42 and v[k,6]<.23:continue
        out.append([i,i+(9 if n in (46,49) else 3),n,vol])
    # Softer pickup and flutter before the main drum kit enters.
    frames=np.lib.stride_tricks.sliding_window_view(x[:15*fs],1024)[::147]
    mag=np.abs(fft.rfft(frames*np.hanning(1024)))
    flux=np.diff(np.log1p(mag),axis=0).clip(0).sum(1)
    for ix in signal.find_peaks(flux,distance=10,height=41)[0]:
        i=snap((ix+4)/300)
        if i>=1056 or any(abs(s-i)<=2 for s,*_ in out):continue
        key=38 if i<78 else 42
        out.append([i,i+3,key,min(82,round(18+.51*flux[ix]))])
    return out
def consolidate(raw):
    lead=mainline()
    bypitch=defaultdict(list)
    for i,j,n,a in lead:bypitch[n].append((i,j))
    def duplicate(i,j,n):
        return any(abs(i-u)<=3 or min(j,v)-max(i,u)>.55*(j-i) for u,v in bypitch[n])
    def bounded(data,poly,merge=2):
        result=[];last={};active=[]
        for i,j,n,a in sorted(data,key=lambda e:(e[0],-e[3])):
            if i<0 or j-i<2:continue
            active=[r for r in active if r[1]>i]
            if n in last:
                r=last[n]
                if i-r[0]<3 or (merge>0 and i-r[1]<=merge):
                    r[1]=max(r[1],j);continue
                if r[1]>i:r[1]=i
            active=[r for r in active if r[1]>i]
            if len(active)>=poly:
                if poly==1 and i-active[0][0]>=3:active.pop()[1]=i
                else:continue
            r=[i,min(END,j),n,a];last[n]=r;active.append(r);result.append(r)
        return sorted(result)
    keys=[r for r in raw['piano'] if not duplicate(*r[:3]) and r[2]<=92]
    # Extract sustained chord tones and a separate active response. Guitar is
    # a separator label; it also contains bowed and keyboard timbres here.
    lines=[r for r in raw['guitar'] if not duplicate(*r[:3]) and r[1]-r[0]>=5]
    strings=[]
    for r in raw['other']:
        i,j,n,a=r
        if duplicate(i,j,n) or n>94:continue
        if any(abs(u-i)<=2 and k==n for u,v,k,_ in keys+lines):continue
        if j-i<=13 and n>=67 and a>=66 and not any(u<=i<v for u,v,_,_ in lines):
            lines.append(r)
        elif j-i>=6 and a>=59:strings.append(r)
    # Suppress upper partials with a coinciding lower octave in the same piano attack.
    keys=[r for r in keys if r[2]<82 or not any(abs(t-r[0])<3 and n==r[2]-12 and v>=r[3]-5 for t,e,n,v in keys)]
    return [lead,bounded(lines,1),bounded(keys,5,0),bounded(strings,4,3),bounded(raw['bass'],1,0),bounded(drumfix(raw['drums']),5,0)]
def report(parts):
    review=[]
    for k,(i,j,n,m) in enumerate(q4,1):
        u,v,p,_=next(row for row in parts[0] if row[0]<=i<row[1])
        inferred=[]
        for s in ('piano','other','guitar','bass'):
            f,o=bpwin(s,i,j)
            inferred.extend([round(float(f[n-21]),3),round(float(f[m-21]),3)])
        hits=['/'.join(names[l] for l in range(1,5) if any(t<=i+2 and e>i and note==cand for t,e,note,a in parts[l])) or '无同音' for cand in (n,m)]
        action='并入前音' if u!=i else '改音' if p!=n else '保留音高'
        review.append([k,i//96+1,round(i%96/24+1,5),round(i*unit,5),nm(n),nm(m),nm(p),action,group(k),*hits,*inferred,'声部待辨' if k in uncertain else '已复核'])
    table('三版71处复核.csv','序号 小节 拍位 网格秒 三版 备选 四版 处理 依据 三版同音伴奏 备选同音伴奏 钢琴原 钢琴备 其他原 其他备 拨弦原 拨弦备 低音原 低音备 标记',review)
    return review
def build():
    parts=consolidate(json.loads((w/'segments4.json').read_text()))
    review=report(parts)
    print([len(p) for p in parts],Counter(row[7] for row in review),Counter(row[-1] for row in review))
    print(Counter(n for i,j,n,a in parts[-1]))
    return parts,review
if __name__=='__main__':build()
