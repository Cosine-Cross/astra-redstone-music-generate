"""Typeset a compact, bilingual, pitch-aligned practice edition on A4 paper."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from pathlib import Path
from pypdf import PdfReader
import os,math,re,json
root=Path(__file__).resolve().parents[1]
work=root/'_work'
data=json.loads((work/'pages.json').read_text(encoding='utf8'))
bars=data['bars']
rows=json.loads((root/'tmp/pdfs/systems.json').read_text(encoding='utf8'))
chap=dict(data['chapters'])
W,H=A4
M=36
L=W-2*M
ink='#172539';grey='#536578';deep='#173949';teal='#0B706F';mint='#DEEEEB';gold='#9D620A';line='#CEDCDA';paper='#FFFFFF'
pdf=root/'交付/02 扒谱/Kaguya · 主旋律校对谱.pdf'
for name,file in [('song','georgia.ttf'),('songi','georgiai.ttf'),('num','consola.ttf'),('nums','consolab.ttf'),('roman','calibri.ttf'),('strong','calibrib.ttf'),('han','msyh.ttc'),('hanb','msyhbd.ttc')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(os.environ['WINDIR'])/'Fonts'/file),subfontIndex=0))
c=canvas.Canvas(str(pdf),pagesize=A4,pageCompression=1,lang='zh-CN')
c.setTitle('Kaguya  /  主旋律校对谱  ·  BlackY')
c.setAuthor('BlackY  /  Audio transcription')
c.setSubject('Piano melody, 170 measures. Concert pitch reference numbers.')
def col(s):return HexColor(s)
def tx(x,y,s,f='han',pt=9,color=ink,where='left'):
    c.setFillColor(col(color));c.setFont(f,pt)
    size=pdfmetrics.stringWidth(s,f,pt)
    xx=x-({'left':0,'right':1,'center':.5}[where])*size
    assert 0<=xx and xx+size<W+.1,(s,x,size)
    c.drawString(xx,H-y,s)
    return size
def rule(x,y,x2,y2,shade=line,width=.55):
    c.setStrokeColor(col(shade));c.setLineWidth(width);c.line(x,H-y,x2,H-y2)
def dot(x,y,r,shade=teal):
    c.setFillColor(col(shade));c.circle(x,H-y,r,fill=1,stroke=0)
def box(x,y,dx,dy,shade):
    c.setFillColor(col(shade));c.rect(x,H-y-dy,dx,dy,stroke=0,fill=1)
def stamp(x,y,r,bg=paper):
    dot(x,y,r,'#D4A553');dot(x+r*.42,y-r*.27,.92*r,bg);dot(x+r*.46,y-.09*r,.12*r,teal)
def ms(t):
    v=int(round(t*100));return '%02d:%02d.%02d'%(v//6000,v//100%60,v%100)
def footer(j):
    rule(M,795,W-M,795,line,.7)
    tx(M,812,'BLACKY    /    KAGUYA', 'strong',9,deep)
    tx(W/2,812,'录音转写    ·    主旋律','han',7.8,grey,'center')
    tx(W-M,812,'%02d   /   12'%j,'num',8.4,teal,'right')
def ribbon(i,title,start,end):
    tx(M,41,'Kaguya','songi',21,ink)
    tx(M+87,40,'BlackY','roman',12,teal)
    tx(W-M,40,title,'hanb',12,ink,'right')
    rule(M,53,W-M,53,deep,1)
    tx(M,69,'第 1 至 18 小节按谱面音高演奏。数字按实音标注，1 = C4。' if start==1 else '高音谱号上方的 8 表示高八度演奏。数字按实音标注，1 = C4。','han',8.1,grey)
    tx(W-M,69,'4/4    ·    168 BPM    /    %03d - %03d'%(start,end),'num',8.1,teal,'right')
    footer(i+1)
def contents():
    c.bookmarkPage('cover');c.addOutlineEntry('读谱说明与段落索引','cover',0,False)
    stamp(W-M-29,66,27)
    tx(M,50,'BLACKY     /     PIANO MELODY','strong',10.5,teal)
    tx(M-1,99,'Kaguya','song',44,ink)
    tx(M+177,97,'主旋律校对谱','hanb',17.5,deep)
    tx(M,122,'录音转写    ·    170 小节    /    1,606 次起音    /    4 拍子    /    每分钟 168 拍','han',10.2,grey)
    rule(M,139,W-M,139,deep,1.1)
    tx(M,165,'读谱方法','hanb',12.5,ink)
    lines=[
      '以第一记钢琴强拍为第 1 小节。录音中的反向渐强在谱前，原曲同步 MIDI 保留了这段时间。',
      '从第 19 小节起，高音谱号上方带 8，演奏时升高一个八度。下方数字标示实际音高，1 到 7 为 C 到 B。',
      '无点 1 是中央 C。上点升八度，下点降八度，0 表示休止。数字只提示音高，节奏与连音请看五线谱。',
      '主旋律从和弦上声部切入，间奏保留交替跑句。滑奏和自由装饰音采用近似时值，逐音时间见校对表。']
    for k,s in enumerate(lines):
        dot(M+2.5,183+16*k,1.2,teal)
        tx(M+12,186+16*k,s,'han',8.75,grey)
    tx(M,272,'段落索引','hanb',12.5,ink)
    tx(W-M,272,'点击行可跳转到对应谱页','han',8.8,teal,'right')
    cols=[M+9,M+43,M+93,M+174,M+306,W-M-9]
    box(M,284,L,20,deep)
    for j,s in enumerate(['段','小节','原曲时间','乐句','听辨重点','页码']):
        tx(cols[j],298,s,'hanb',8,'#FFFFFF','right' if j==5 else 'left')
    cues=['以三连音展开上行与回落','每小节五次切分重音','和弦延音后留出空拍','辨认下行主题和句末跑动','同一动机在两个八度交替','听清三连音里的半音装饰','外声部与内声部相互交接','高音 E 与 F 快速交替','长音之间穿插十六分音符','再现的结尾另有下行滑奏','节奏错位后回到和弦','低力度三连音重新进入','八度交替逐渐加快','转为降 B 小调，主题上移半音','高音动机连续重复并变形','密集十六分音符推进','最后的和弦和下行滑奏']
    for j,(b,name) in enumerate(chap.items()):
        y=304+j*23
        if j%2==0:box(M,y,L,23,'#F1F7F6')
        row=next(r for r in rows if r['start']<=b<=r['end'])
        pg=row['page']+1
        for k,v in enumerate([bars[b-1]['section'],'%03d'%b,ms(bars[b-1]['t']),name,cues[j],'%02d'%pg]):
            tx(cols[k],y+15,v,['nums','num','num','hanb','han','num'][k],[10,8.8,8.8,8.6,8.2,8.8][k],[teal,grey,grey,ink,grey,teal][k],'right' if k==5 else 'left')
        c.linkAbsolute(name,'page%d'%pg,(M,H-y-23,W-M,H-y),thickness=0)
    rule(M,695,W-M,695,deep,.85)
    tx(M,723,'校对提示','hanb',10,gold)
    tx(M,744,'快速滑奏和多个声部重叠时，个别音符较难辨认。可在同步试听页切换原钢琴与独奏，慢放核对。','han',8.6,grey)
    tx(M,761,'调号在第 138 小节改变。数字仍按固定音高书写，升降号每音注明，便于与 MIDI 和音符盒坐标对照。','han',8.6,grey)
    footer(1)
    c.showPage()
def vectors(r,x,y,scale):
    c.saveState()
    c.translate(x,H-y)
    c.scale(scale,-scale)
    c.translate(0,-r['y0'])
    c.setFillColor(col(ink));c.setStrokeColor(col(ink))
    c.setLineJoin(1);c.setLineCap(0)
    for v in r['vectors']:
        if v[0]=='E':
            _,x1,y1,rx,ry=v;c.ellipse(x1-rx,y1-ry,x1+rx,y1+ry,stroke=0,fill=1)
        if v[0]=='R':
            _,x1,y1,ww,hh,lw=v;c.setLineWidth(lw);c.rect(x1,y1,ww,hh,stroke=1,fill=0)
        if v[0]=='P':
            _,commands,lw,led=v
            p=c.beginPath()
            for op,*coords in commands:
                if op=='M':p.moveTo(*coords)
                elif op=='L':p.lineTo(*coords)
                elif op=='C':p.curveTo(*coords)
                elif op=='Z':p.close()
                else:raise ValueError(op)
            c.setLineWidth(max(1.,lw))
            c.drawPath(p,stroke=int(lw>0),fill=int(lw==0),fillMode=1)
    c.restoreState()
def degree(x,y,p,spelling,size=9.25):
    if not p:
        tx(x,y,'0','num',size,grey,'center');return
    name,acc,octv=spelling
    n=str('CDEFGAB'.index(name)+1)
    tx(x,y,n,'nums',size,teal,'center')
    if acc:
        # Vector accidentals compact enough for the note-aligned digit row.
        r=size/9;xx=x-4.7*r;yy=y-3.7*r
        if acc==1:
            for dx in [-.8,.8]:rule(xx+dx,yy-2.5*r,xx+dx,yy+2.5*r,teal,.43)
            for dy in [-1,1]:rule(xx-1.7*r,yy+.54+dy*r,xx+1.7*r,yy-.54+dy*r,teal,.7)
        else:
            tx(xx,yy+2,'b','songi',size*.81,teal,'center')
    for k in range(abs(octv-4)):
        dot(x,y-8.05-k*2.33 if octv>4 else y+2.29+k*2.25,.80 if size>=9 else .7,teal)
def drawrow(r,ytop,h):
    b=r['start'];end=r['end'];group=bars[b-1:end]
    scale=L/20920
    if b==170:scale*=1.11
    height=(r['y1']-r['y0'])*scale
    y=ytop+13
    rule(M,ytop,W-M,ytop,line,.45)
    tx(M,y,'M %03d'%b+(' - %03d'%end if end!=b else ''),'nums',8.45,teal)
    tx(M+76,y,ms(group[0]['t']),'num',8.5,grey)
    starts=[a['m'] for a in group if a['section']]
    labels=[bars[j-1]['section']+'  '+chap[j]+'  /  '+str(j) for j in starts]
    if labels:tx(M+151,y,'     '.join(labels),'hanb',8.3,ink)
    tags=[str(q['m']) for q in group if q['free']]
    if tags:tx(W-M,y,'、'.join(tags)+' 小节  ·  自由时值','han',8.0,gold,'right')
    y2=ytop+h-15.4
    start=y+6.9+((y2-16)-(y+6.9+height))*.5
    assert start>y+3,(r['start'],height,start-y)
    vectors(r,M,start,scale)
    notes=[n for bar in group for n in bar['notes']]
    loc=r['loc']
    for j,((x,_,isnote),n) in enumerate(zip(loc,notes)):
        d=min(x-loc[j-1][0] if j>0 else 1300,loc[j+1][0]-x if j<len(notes)-1 else 1300)*scale
        sz=7.35 if d<8.7 else 8.2 if d<10.25 else 9.3
        if n[5]:sz=7.1
        degree(M+scale*x,y2,n[0],n[-1],sz)
    for x in r['bars'][:end-b+1]:
        rule(M+scale*x,y2-10,M+scale*x,y2+2.3,'#9CBDB9',.54)
    if b==170:
        tx(W-M,y2-28,'尾音渐隐','hanb',10,teal,'right')
        tx(W-M,y2-11,'录音保留至 04:15.49','han',8.2,grey,'right')
def main():
    contents()
    heads=['三连音与切分','主题 A','八度应答','钢琴间奏与颤音','主题 B 与再现','再现与展开','展开与第二段间奏','三连音变奏','转调与再现','尾段变奏','终段与滑奏']
    for i in range(1,len(heads)+1):
        rr=[a for a in rows if a['page']==i]
        c.bookmarkPage('page%d'%(i+1))
        c.addOutlineEntry('%03d   '%rr[0]['start']+heads[i-1],'page%d'%(i+1),0,False)
        ribbon(i,heads[i-1],rr[0]['start'],rr[-1]['end'])
        yy=82
        weight=[max(42,(r['y1']-r['y0'])*L/20920) for r in rr]
        free=(788-82-sum(weight))/len(rr)
        for r,sz in zip(rr,weight):
            drawrow(r,yy,sz+free)
            yy+=sz+free
        c.showPage()
    c.save()
    read=PdfReader(str(pdf))
    assert len(read.pages)==12
    assert '主旋律校对谱' in read.pages[0].extract_text()
    assert '尾音渐隐' in read.pages[-1].extract_text()
    assert len(read.pages[0]['/Annots'])==17
    print(len(read.pages),'pages',pdf.name,pdf.stat().st_size)
if __name__=='__main__':main()
