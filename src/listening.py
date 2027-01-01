"""Pack the data and vector score into a network-free HTML listening desk."""
from export_audio import *
from keyboard import *
from sheet import spelling,indices,engraved
import re
WEB=D/'Kaguya · 同步试听.html'
def system_paths(r):
    # Collapse many Verovio paths into a few outlines, without any web fonts.
    paths=defaultdict(list)
    def num(v):return str(round(v))
    for g in r['vectors']:
        if g[0]=='E':
            _,x,y,rx,ry=g
            paths[0].append('M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 %s 0Z'%(num(x-rx),num(y),num(rx),num(ry),num(rx*2),num(rx),num(ry),num(-rx*2)))
        if g[0]=='R':
            _,x,y,xw,yh,sw=g
            paths[sw].append('M%d %dh%dv%dh%dZ'%(x,y,xw,yh,-xw))
        if g[0]=='P':
            _,cmds,sz,_=g
            s=''.join(p[0]+' '.join(num(n) for n in p[1:]) for p in cmds)
            paths[sz].append(s)
    return [[float(l),''.join(v)] for l,v in paths.items()]
def webpage():
    a=read_notes()
    solo=[e for e in a if e.part=='lead']
    rows=json.loads((root/'tmp/pdfs/systems.json').read_text(encoding='utf8'))
    sec=[];ix=0;syss=[]
    for row in rows:
        b0,b1=row['start'],row['end']
        b0time=bt(b0)
        at=[];chords=[]
        for e in solo:
            if b0<=e.b<=b1:
                loc=[k for k in row['loc'] if k[-1]][len(at)]
                at.append([round(e.t,5),round(loc[0]),round(loc[1])])
        syss.append([b0,b1,round(row['y0'])-120,round(row['y1']-row['y0'])+240,at,system_paths(row),row['page']+1])
    assert sum(len(e[4]) for e in syss)==len(solo)
    tips=[
       '开头先听渐强，钢琴第一拍落在 00:02.589。',
       '每拍三音，低音 A 与降 B 在小节之间交替。',
       '注意一小节内五次短促的和弦重音。',
       '低音和弦停留，再由三个单音引入主题。',
       '开头的下行主题和十六分音符跑句交替。',
       '相似的节奏先在中音区回答，再上移八度。',
       '三连音里穿插半音装饰，留意第 54、56 小节。',
       '外声部与中间跑句轮流承担旋律。',
       '第 69 小节有 E7、F7 交替的衰减颤音。',
       '拉长的四分音符之间插入下行十六分跑句。',
       '主题返回。第 102、103 小节换了新的收尾。',
       '切分节奏和快速跑句叠在一起，之后留出一个空小节。',
       '高音三连音轻声进入，逐渐恢复力度。',
       '相近的三连音上叠加了更多内声部。',
       '比前一次主题 B 高半音，转入降 B 小调。',
       '快速反复的音组里，重音和句尾不断变化。',
       '连续的十六分跑句向高音区推进。',
       '三个高音和弦后向下滑奏，结尾留有混响和静音。']
    for (b,txt),tip in zip(chapters,tips,strict=True):
        sec.append([b,txt,round(bt(b),6) if b else 0,tip])
    with (SCORE/'主旋律逐音校对.csv').open('r',encoding='utf-8-sig') as f:
        flags=[r[-1] for r in list(csv.reader(f))[1:]]
    hits=[]
    for tick,tile,e in events(a):
        if e.part!='lead':continue
        s,acc,o=spelling(e.p,e.b)
        label=s+{-1:'♭',0:'',1:'♯'}[acc]+str(o)
        hits.append([round(e.t,6),e.p,round(e.d,4),e.b,label,tick,tile.i,tile.n,*tile.pos,flags[len(hits)]])
    accompaniment=[[round(e.t,5),e.p,round(e.d,4),PARTS.index(e.part),round(e.t*20)] for e in a if e.part!='lead']
    def waveform(x,n=1220):
        z=x[:len(x)//n*n].reshape(n,-1)
        a=np.sqrt(np.mean(z**2,axis=1))
        return np.clip(np.rint(a*255/np.percentile(a,99.8)),1,255).astype(int).tolist()
    refs=[['原录音','../../BlackY - Kaguya.mp3','使用当前目录上两级的用户录音。切换时保留原曲时间。',.56]]
    titles=['全曲重奏','主旋律','红石全曲','红石独奏','通用音色','原钢琴','重奏＋原伴奏','红石长卷','精细时序']
    for k,((_,title,desc),txt) in enumerate(zip(tracks,titles,strict=True)):
        refs.append([txt,'01 试听/'+title+'.mp3',desc,.98 if not k else 1])
    refs.append(['实机演出','04 实机演示/Kaguya · 月下演奏会.mp4','Minecraft 26.4 实机录制，音符盒现场发声。单击画面暂停，双击全屏。',1])
    from rail import assigned
    rail=[(tick,tile,pos) for tick,tile,pos in assigned(a) if tile.part=='lead' and tile.alt==0]
    for hit,(tick,tile,pos) in zip(hits,rail,strict=True):
        assert hit[5]==tick and hit[1]==tile.pitch
        hit.extend(pos)
    obj=dict(mel=hits,other=accompaniment,systems=syss,sec=sec,src=refs,wave=waveform(au),dur=duration,spb=spb,first=t0)
    html=(root/'src/listening.html').read_text(encoding='utf8')
    WEB.write_text(html.replace('/*KG_SCORE*/',json.dumps(obj,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
    print(WEB.name,WEB.stat().st_size,len(hits),len(accompaniment))
if __name__=='__main__':webpage()
