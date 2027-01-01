"""Read the saved chunks back independently and package only a clean, stopped world."""
from readsave import Save,n
from stage import *
from events_audio import verify
from PIL import Image,ImageDraw
import hashlib, io
def icon():
    # Draw a small pixel mark from the same crescent and dark teal palette as the stage.
    im=Image.new('RGB',(64,64))
    d=ImageDraw.Draw(im)
    for y in range(64):
        for x in range(64):
            r=hypot(x-26,y-23)
            s=hypot(x-33,y-18)
            k=math.exp(-max(r-13,0)/12)
            c=(8+int(23*k),17+int(29*k)+int(17*y/64),34+int(21*k))
            if r<16 and s>14.25:c='#fff3be' if r<14.7 else '#ffcc79'
            im.putpixel((x,y),c if not isinstance(c,str) else tuple(bytes.fromhex(c[1:])))
    for x,y,r in [(30,19,2),(49,8,1),(5,9,0),(56,32,2),(7,36,1),(44,23,0),(14,5,0),(25,27,0),(39,12,0)]:
        d.line((x-r,y,x+r,y),fill='#fff4cf')
        d.line((x,y-r-1,x,y+r+1),fill='#fff4cf')
    for y,col,off in [(46,'#26677b',.3),(51,'#379c9b',2.3),(56,'#18415b',3.6)]:
        for x in range(64):
            v=y+round(2.6*math.sin(x*.145+off))
            d.line((x,v,x,63),fill=col)
    for x in range(1,64,4):
        h=round(3+abs(5*math.sin(x*.33)))
        d.rectangle((x,64-h,x+1,63),fill='#f1ca84' if x%3==0 else '#70dfd1')
    for ox,oy,col in [(1,2,'#142036'),(0,0,'#f8b9c7')]:
        for x,y in [(34,40),(47,36)]:
            d.ellipse((x-6+ox,y-2+oy,x+2+ox,y+4+oy),fill=col)
            d.rectangle((x+ox,y-15+oy,x+2+ox,y+oy),fill=col)
        d.polygon([(34+ox,24+oy),(49+ox,20+oy),(49+ox,24+oy),(34+ox,28+oy)],fill=col)
    return im
def blockname(b):return str(b if isinstance(b,str) else b.get('id',b.get(''))).replace('minecraft:','')
def audit(src,notes):
    s=Save(src)
    assert s.data['Version']['Name']=='26.4' and int(s.data['DataVersion'])==5136
    assert 'file/kaguya.zip' in s.data['DataPacks']['Enabled']
    assert list(s.data['spawn']['pos'])==[0,67,0]
    assert 'Player' not in s.data and not list((s.s/'players').rglob('*.dat'))
    assert not n.load(s.s/'dimensions/minecraft/overworld/data/minecraft/chunk_tickets.dat')['data']
    rules=n.load(s.s/'data/minecraft/game_rules.dat')['data']
    assert not any(rules['minecraft:'+k] for k in ['advance_time','advance_weather','spawn_mobs','respawn_radius','random_tick_speed'])
    assert n.load(s.s/'data/minecraft/world_clocks.dat')['data']['minecraft:overworld']['total_ticks']==18000
    assert not any(int(t.get('Score',0)) for t in n.load(s.s/'data/minecraft/scoreboard.dat')['data']['PlayerScores'])
    with zipfile.ZipFile(s.s/'datapacks/kaguya.zip','r') as z:
        assert z.testzip()==None
        assert not any(a.endswith(('.ogg','.mp3','.wav')) for a in z.namelist())
        assert not any(b'playsound' in z.read(a) for a in z.namelist() if a.endswith('mcfunction'))
    for tile in array(notes):
        t=tile
        b=s.block(*t.pos)
        assert blockname(b)=='note_block' and b['properties']['instrument']==t.i and int(b['properties'].get('note',0))==t.n,(t,b)
        assert blockname(s.block(*t.lamp))=='redstone_lamp'
        assert blockname(s.block(*t.power))=='air'
        assert blockname(s.block(t.x,t.y-1,t.z))==t.block
        assert blockname(s.block(t.x,t.y+1,t.z))=='air'
    for x,name,cn,en,base,button,c in buttons:
        assert blockname(s.block(x,67,-3))==base
        assert blockname(s.block(x,68,-3))==button
        key=next(q for q in s.chunk(x//16,-1)['block_entities'] if q['x']==x and q['z']==-2 and q['y']==67)
        assert key['front_text']['messages'][1]==cn and key['front_text']['messages'][2]==en
    # Compare block types for the entire stage, including remote signs and lanterns.
    expected,_=world(notes)
    diff=[]
    for p,b in expected.items():
        got=blockname(s.block(*p))
        if got!=b.split('[')[0]:diff.append((p,b,got))
    print('Read-back:',len(expected),'blocks;',len(diff),'changed block types',diff[:4])
    assert not diff
    return str(s.data['LevelName'])
def hashrecord(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def export(src,trace):
    notes=read_notes()
    verify(trace,notes)
    src=WORLDDIR/src
    print(audit(src,notes))
    out=w/'install'/WORLDNAME
    out.mkdir(exist_ok=True,parents=True)
    included=[]
    for f in src.rglob('*'):
        rel=f.relative_to(src)
        if f.name.endswith(('.lock','_old','.tmp')):continue
        if f.is_dir():(out/rel).mkdir(exist_ok=True,parents=True)
        if f.is_file():
            (out/rel).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(f,out/rel)
            included.append(rel.as_posix())
    icon().save(out/'icon.png')
    included.append('icon.png')
    assert set(included)=={q.relative_to(out).as_posix() for q in out.rglob('*') if q.is_file()}
    rec={f:hashrecord(out/f) for f in sorted(included)}
    (w/'world_files.json').write_text(json.dumps(rec,indent=2),encoding='utf8')
    target=MCDIR/'Kaguya_Moonstage_168.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for f in sorted(included):z.write(out/f,arcname=WORLDNAME+'/'+f)
    with zipfile.ZipFile(target) as z:
        assert z.testzip()==None
        for f,h in rec.items():assert hashlib.sha256(z.read(WORLDNAME+'/'+f)).hexdigest()==h
    print(target.name,target.stat().st_size,hashrecord(target))
if __name__=='__main__':export(sys.argv[1],sys.argv[2])
