"""Melody engraving. Preserve all attacks, use readable tuplets for free ornamental runs."""
from midiout import *
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from typing import NamedTuple
from itertools import groupby
DIV=3360
class Item(NamedTuple):
    p:int
    length:F       # nominal, in 16ths
    unit:object=None  # integer A for A:N tuplet, N normal
    start:bool=False
    stop:bool=False
    grace:bool=False
    tenuto:bool=False
    def real(self):
        if self.grace:return F(0)
        return self.length*F(self.unit[1],self.unit[0]) if self.unit else self.length
def engraved(m,notes):
    seq=[e for e in notes if e.b==m and e.part=='lead']
    out=[]
    def regular(p,d):out.append(Item(p,F(d)))
    def grace(p):out.append(Item(p,F(1),grace=True))
    def tuplet(a,l,n,k):
        for i,p in enumerate(a):
            out.append(Item(p,F(l[i]) if type(l)==list else F(l),(n,k),i==0,i==len(a)-1))
    def even(a,dx=1):
        for p in a:regular(p,dx)
    def plain(a,st=0,end=16):
        if not a:regular(0,end-st);return
        if a[0].u>st:regular(0,a[0].u-st)
        for j,e in enumerate(a):
            endu=a[j+1].u if j+1<len(a) else end
            regular(e.p,F(endu-e.u).limit_denominator(16))
    def trip(a):
        assert len(a)%3==0
        for k in range(0,len(a),3):tuplet(a[k:k+3],2,3,2)
    p=[e.p for e in seq]
    if m==34:
        regular(0,2);even(p[:10])
        even(p[10:-1],F(1,4));regular(p[-1],F(1,2))
    elif m==50:
        regular(0,2)
        for v,l in zip(p,[1.5,.25,.25,.5,3.5,2,1,2,1,2]):regular(v,l)
    elif m in [54,56]:
        trip(p[:6]);grace(p[6]);trip(p[7:])
    elif m==57:
        regular(p[0],4);even(p[1:5])
        tuplet(p[5:10],1,5,4);tuplet(p[10:],1,5,4)
    elif m==103:
        even(p[:8]);even(p[8:-1],F(1,4));regular(0,2);regular(p[-1],2)
    elif m==121:
        regular(0,8);tuplet(p,4,3,2)
    elif m==123:
        trip(p[:9]);tuplet(p[9:],[2,2,1,1],3,2)
    elif m in (129,133):
        trip(p[:6]);plain(seq[6:],8)
    elif m==134:
        plain(seq[:-2],0,15);even(p[-2:],F(1,2))
    elif m==136:
        regular(p[0],3);regular(p[1],1)
        tuplet(p[2:5],2,3,2);even(p[5:])
    elif m==137:
        tuplet(p[:5],1,5,4);tuplet(p[5:10],1,5,4)
        even(p[10:-1],F(1,4));regular(p[-1],4)
    elif m==170:
        regular(0,2)
        for j in range(0,21,3):tuplet(p[j:j+3],.5,3,2)
        tuplet(p[21:],[.5,1],3,2);regular(0,2);regular(0,4)
    elif m in [*range(1,9),*range(51,57),*range(122,134)]:trip(p)
    else:plain(seq)
    assert [e.p for e in out if e.p]==p
    assert sum(e.real() for e in out)==16,(m,out)
    return out
def spelling(p,b):
    if b<138:s='C C# D D# E F F# G G# A Bb B'.split()
    else:s='C Db D Eb E F Gb G Ab A Bb B'.split()
    if b in [38,46,63,64,65,66,86,107,118]:s[3]='Eb'
    if b in (63,64):s[8]='Ab'
    if b==56:s[10]='A#'
    name=s[p%12]
    return name[0],{'':0,'#':1,'b':-1}[name[1:]],p//12-1
types={16:('whole',0),12:('half',1),8:('half',0),6:('quarter',1),4:('quarter',0),3.5:('eighth',2),3:('eighth',1),2:('eighth',0),1.5:('16th',1),1:('16th',0),.75:('32nd',1),.5:('32nd',0),.25:('64th',0)}
def beamdata(items,m):
    # Partition beams into beats. The 64th-note slides are split in fours.
    gr=[];st=F(0);id=0
    levels={'eighth':1,'16th':2,'32nd':3,'64th':4}
    for i,n in enumerate(items):
        if n.start:id+=1
        part=('t',id) if n.unit else ('b',int(st//4))
        if n.length==.25 or m==34 and i==len(items)-1:part=('run',int(st))
        if m==170 and n.unit:part=('slide',int((st-2)//2))
        if n.length not in types:raise ValueError((m,st,n.length))
        k=levels.get(types[n.length][0],0) if n.p and not n.grace else 0
        gr.append((part,k))
        st+=n.real()
    ret=defaultdict(list)
    for j,(part,depth) in enumerate(gr):
        if depth==0:continue
        l=gr[j-1][1] if j and gr[j-1][0]==part else 0
        r=gr[j+1][1] if j<len(items)-1 and gr[j+1][0]==part else 0
        if not l and not r:continue
        for k in range(1,depth+1):
            if l>=k and r>=k:v='continue'
            elif l>=k:v='end'
            elif r>=k:v='begin'
            else:v='backward hook' if l else 'forward hook'
            ret[j].append((k,v))
    return ret
def elem(pa,tag,v=None,**kw):
    n=ET.SubElement(pa,tag,{a.replace('_','-'):str(b) for a,b in kw.items()})
    if v!=None:n.text=str(v)
    return n
letters='ABCDEFGHJKLMNPQRS'
indices={m:letters[j] for j,(m,_) in enumerate(chapters[1:])}
freebars=(34,50,57,103,136,137,170)
def write_xml(data,target,render=False):
    root=ET.Element('score-partwise',version='4.0')
    work=elem(root,'work');elem(work,'work-title','Kaguya')
    ident=elem(root,'identification')
    elem(ident,'creator','BlackY',type='composer')
    elem(ident,'creator','Audio transcription / Melody',type='arranger')
    elem(elem(ident,'encoding'),'software','Kaguya / Local transcription')
    lst=elem(root,'part-list')
    part=elem(lst,'score-part',id='P1');elem(part,'part-name','Piano' if not render else '')
    inst=elem(part,'score-instrument',id='P1-I1');elem(inst,'instrument-name','Grand Piano')
    mi=elem(part,'midi-instrument',id='P1-I1');elem(mi,'midi-channel',1);elem(mi,'midi-program',1)
    main=elem(root,'part',id='P1')
    for b in range(1,171):
        measure=elem(main,'measure',number=str(b))
        if b in [1,138]:
            a=elem(measure,'attributes')
            if b==1:elem(a,'divisions',DIV)
            k=elem(a,'key');elem(k,'fifths',0 if b==1 else -5);elem(k,'mode','minor')
            if b==1:
                t=elem(a,'time');elem(t,'beats',4);elem(t,'beat-type',4)
                clef=elem(a,'clef');elem(clef,'sign','G');elem(clef,'line','2')
        if b==19 and not render:
            a=elem(measure,'attributes')
            clef=elem(a,'clef');elem(clef,'sign','G');elem(clef,'line','2')
            elem(clef,'clef-octave-change',1)
        if b==1:
            d=elem(measure,'direction',placement='above')
            if not render:
                met=elem(elem(d,'direction-type'),'metronome')
                elem(met,'beat-unit','quarter');elem(met,'per-minute',168)
            else:elem(elem(d,'direction-type'),'words','')
            elem(d,'sound',tempo='168')
        if b in indices:
            d=elem(measure,'direction',placement='above')
            elem(elem(d,'direction-type'),'rehearsal',indices[b],enclosure='square')
        if b in freebars and not render:
            d=elem(measure,'direction',placement='above')
            elem(elem(d,'direction-type'),'words','gliss. libero' if b in (34,103,137,170) else 'rubato',font_style='italic')
        items=engraved(b,data)
        beams=beamdata(items,b)
        persistent={}
        for j,item in enumerate(items):
            no=elem(measure,'note')
            if item.grace:elem(no,'grace',slash='yes')
            if item.p:
                s,acc,octave=spelling(item.p,b)
                pitch=elem(no,'pitch')
                elem(pitch,'step',s)
                if acc:elem(pitch,'alter',acc)
                elem(pitch,'octave',octave-int(render))
            elif b==120:elem(no,'rest',measure='yes')
            else:elem(no,'rest')
            dur=item.real()*DIV/4
            assert dur.denominator==1
            if not item.grace:elem(no,'duration',int(dur))
            elem(no,'voice','1')
            typ,dots=types[item.length]
            if b!=120:elem(no,'type',typ)
            for _ in range(dots):elem(no,'dot')
            if item.p:
                last=persistent.get((s,octave),-1 if b>=138 and s in 'BEADG' else 0)
                if acc!=last:
                    elem(no,'accidental',{-1:'flat',0:'natural',1:'sharp'}[acc])
                    persistent[s,octave]=acc
            if item.unit:
                mod=elem(no,'time-modification')
                elem(mod,'actual-notes',item.unit[0]);elem(mod,'normal-notes',item.unit[1])
            for k,kind in beams[j]:elem(no,'beam',kind,number=k)
            if item.start or item.stop or 9<=b<=16:
                notation=elem(no,'notations')
                if item.start:elem(notation,'tuplet',type='start',bracket='yes' if b==121 else 'no',show_number='actual')
                if item.stop:elem(notation,'tuplet',type='stop')
                if 9<=b<=16:elem(elem(notation,'articulations'),'staccato')
        if b==170:elem(elem(measure,'barline',location='right'),'bar-style','light-heavy')
    ET.indent(root,space='  ')
    target.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='utf8',xml_declaration=False))
    check_xml(target,data,render)
def check_xml(src,data,render=False):
    expected=[(e.b,e.p) for e in data if e.part=='lead']
    got=[]
    for m in ET.parse(src).findall('part/measure'):
        b=int(m.get('number'))
        assert sum(int(d.text) for d in m.findall('note/duration'))==4*DIV
        for p in m.findall('note/pitch'):
            # Read sounding pitch back from the written step, octave and alteration.
            keyno=pitch(p.findtext('step')+p.findtext('octave'))+int(p.findtext('alter','0'))+int(render)*12
            got.append((b,keyno))
    assert got==expected
    print(src.name,len(got),'attacks checked in 170 complete measures')
def make():
    data=read_notes()
    write_xml(data,SCORE/'Kaguya · 主旋律.musicxml')
    write_xml(data,w/'written.musicxml',True)
    bars=[]
    for b in range(1,171):
        a=engraved(b,data)
        bars.append(dict(m=b,t=bt(b),section=indices.get(b,''),free=b in freebars,notes=[
             [n.p,float(n.real()),float(n.length),n.unit[0] if n.start else 0,n.stop,n.grace,'' if not n.p else spelling(n.p,b)] for n in a]))
    (w/'pages.json').write_text(json.dumps(dict(bars=bars,chapters=chapters[1:]),ensure_ascii=False),encoding='utf8')
if __name__=='__main__':make()
