"""Run with the bundled Python 3.12. Engrave and export each Verovio system as vectors."""
import json,sys,re,math,xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).resolve().parents[1]
w=root/'_work'
out=root/'交付'/'02 扒谱'
temp=root/'tmp/pdfs'
temp.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(w/'print'))
import verovio
PAGES=[
[1,4,7,9,13],
[19,23,27,31,34],
[35,39,43,47,49],
[51,54,57,60,63,66],
[71,75,79,83,87],
[91,95,99,103,104],
[108,111,115,118,122],
[125,128,131,134,137],
[138,142,146,150,153],
[155,157,159,161,163],
[165,167,169,170]]
def name(el):return el.tag.split('}')[-1]
T=lambda s:[float(a) for a in re.findall(r'-?(?:\d*\.)?\d+(?:[eE][+-]?\d+)?',s)]
def translate(t,prev=(1.,1.,0.,0.)):
    a,b,c,d=prev
    for typ,arg in re.findall(r'(\w+)\((.*?)\)',t):
        u=T(arg)
        if typ=='translate':
            c+=a*u[0];d+=b*(u[1] if len(u)>1 else 0)
        elif typ=='scale':
            a*=u[0];b*=u[-1]
        else:raise ValueError(t)
    return a,b,c,d
def convert(sysel,paths):
    out=[];loc=[];bars=[];points=[]
    def visit(e,tr=(1,1,0,0),cls=()):
        kind=name(e)
        cl=e.get('class','').split()
        if set(cl)&{'placeholder','mNum','tempo','dir','reh','label','labelAbbr','pgHead','pgFoot'}:return
        cls=cls+tuple(cl)
        state=translate(e.get('transform',''),tr)
        a,b,c,d=state
        if kind=='use':
            k=e.get('{http://www.w3.org/1999/xlink}href').lstrip('#')
            if ('notehead' in cls or 'rest' in cls or 'mRest' in cls) and 'dots' not in cls:
                loc.append([c+115,d,('notehead' in cls)])
            visit(paths[k],state,cls)
        elif kind=='path':
            eq=e.get('d','')
            seq=re.findall(r'[MLCQZ]|-?(?:\d*\.)?\d+(?:[eE][+-]?\d+)?',eq)
            commands=[];j=0;start=None
            while j<len(seq):
                op=seq[j];j+=1
                nn={'M':2,'L':2,'C':6,'Z':0,'Q':4}[op]
                v=[]
                for x,y in zip(seq[j:j+nn:2],seq[j+1:j+nn:2]):
                    p=(round(float(x)*a+c,2),round(float(y)*b+d,2))
                    v.extend(p);points.append(p)
                j+=nn
                if op=='Q':
                    x0,y0=commands[-1][-2:]
                    x1,y1,x2,y2=v
                    op='C';v=[(x0+2*x1)/3,(y0+2*y1)/3,(x2+2*x1)/3,(y2+2*y1)/3,x2,y2]
                commands.append([op,*v])
            width=abs(float(e.get('stroke-width',0))*a)
            if 'barLine' in cls:bars.append(commands[0][1])
            out.append(['P',commands,width,'ledgerLines' in cls])
        elif kind=='polyline':
            xy=T(e.get('points'));xy=[(a*x+c,b*y+d) for x,y in zip(xy[::2],xy[1::2])]
            points.extend(xy)
            out.append(['P',[['M',*xy[0]],*[['L',*p] for p in xy[1:]]],float(e.get('stroke-width','14')),False])
        elif kind=='polygon':
            xy=T(e.get('points'));xy=[(a*x+c,b*y+d) for x,y in zip(xy[::2],xy[1::2])]
            points.extend(xy)
            out.append(['P',[['M',*xy[0]],*[['L',*p] for p in xy[1:]],['Z']],0,False])
        elif kind=='ellipse':
            vals=[c+a*float(e.get('cx')),d+b*float(e.get('cy')),abs(a)*float(e.get('rx')),abs(b)*float(e.get('ry'))]
            out.append(['E',*vals]);points.append(vals[:2])
        elif kind=='rect':
            v=[c+a*float(e.get('x')),d+b*float(e.get('y')),a*float(e.get('width')),b*float(e.get('height'))]
            out.append(['R',*v,float(e.get('stroke-width','0'))])
        elif kind in ['g','svg']:
            for child in e:visit(child,state,cls)
        elif kind not in ['desc','title']:raise ValueError(kind)
    visit(sysel)
    xp,yp=zip(*points)
    measures=[m for m in sysel.iter() if m.get('class')=='measure']
    return dict(y0=min(yp),y1=max(yp),x0=min(xp),x1=max(xp),loc=loc,vectors=out,bars=bars,count=len(measures))
def main():
    music=ET.parse(next(out.glob('*.musicxml')))
    starts=sum(PAGES,[]);pages=[p[0] for p in PAGES]
    music.find('part-list/score-part/part-name').text=''
    for m in music.findall('part/measure'):
        b=int(m.get('number'))
        if b in starts and b!=1:
            m.insert(0,ET.Element('print',{'new-page' if b in pages else 'new-system':'yes'}))
        for d in m.findall('direction'):m.remove(d)
    t=verovio.toolkit()
    opts=dict(header='none',footer='none',svgTextAsPaths=True,svgViewBox=True,font='Bravura',
              pageWidth=2170,pageHeight=3050,unit=9,breaks='encoded',spacingLinear=.23,spacingNonLinear=.55,
              pageMarginTop=50,pageMarginBottom=50,pageMarginLeft=40,pageMarginRight=40,mnumInterval=0)
    assert t.setOptions(opts)
    if not t.loadData(ET.tostring(music.getroot(),encoding='unicode')):raise ValueError(t.getLog())
    print('verovio',t.getVersion(),t.getPageCount(),'pages')
    data=json.loads((w/'pages.json').read_text(encoding='utf8'))
    musicrows=[];index=0
    for i in range(1,t.getPageCount()+1):
        s=t.renderToSVG(i)
        (temp/f'staff{i}.svg').write_text(s,encoding='utf8')
        r=ET.fromstring(s);defs={e.get('id'):e for e in r.iter() if e.get('id')}
        systems=[el for el in r.iter() if el.get('class')=='system']
        print('page',i,len(systems),end=' ')
        for sysel in systems:
            row=convert(sysel,defs)
            start=starts[index];end=starts[index+1] if index+1<len(starts) else 171
            assert row['count']==end-start,(start,end,row['count'])
            row['start']=start;row['end']=end-1;row['page']=i
            expect=[n for b in data['bars'][start-1:end-1] for n in b['notes']]
            assert len(row['loc'])==len(expect),(start,len(row['loc']),len(expect))
            for orig,z in zip(expect,row['loc']):assert bool(orig[0])==z[2]
            print('%d/%d'%(start,round(row['x1']/1000)),end=' ')
            musicrows.append(row);index+=1
        print()
    assert len(starts)==len(musicrows)
    (temp/'systems.json').write_text(json.dumps(musicrows,separators=(',',':')),encoding='utf8')
if __name__=='__main__':main()
