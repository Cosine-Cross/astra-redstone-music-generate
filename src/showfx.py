"""Score-synchronised stage lights. The effects never power a note or play a sound."""
from concert import *
from collections import defaultdict
WARM='ochre_froglight'
ICE='sea_lantern'
ROSE='pearlescent_froglight'
def piano_keys():
    j=-14
    for p in range(55,102):
        black=p%12 in (1,3,6,8,10)
        if black:
            yield p,(j-.267,67.13,-5.94),(.534,.33,2.76),'black_concrete'
        else:
            yield p,(j+.024,66.76,-5.97),(.952,.36,4.73),'smooth_quartz'
            j+=1
def piano():
    a=[]
    for p,pt,sc,state in piano_keys():
        a.append('summon minecraft:block_display '+angles(pt)+' '+
          '{Tags:["kg.key","kg.key%d"],teleport_duration:1,block_state:"minecraft:%s",brightness:{sky:10,block:12},'% (p,state)+
          'transformation:{translation:[0f,0f,0f],scale:[%.3ff,%.3ff,%.3ff],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}'%sc)
    return a
def resetfx():
    a=['kill @e[type=minecraft:block_display,tag=kg.beam]',
       'kill @e[type=minecraft:block_display,tag=kg.key]',
       'fill -23 78 -36 23 81 -36 minecraft:air']
    for s in [-1,1]:
        for j in range(12):
            a.append('setblock %d %d %d minecraft:%s'%(*strip(s,j),'cyan_terracotta' if s<0 else 'brown_terracotta'))
    return a
def palette(bar):
    if bar<9 or 51<=bar<67 or 121<=bar<136:return ICE,'0.23,0.96,0.91'
    if bar>=138 or 71<=bar<87:return ROSE,'1.0,0.4,0.64'
    return WARM,'1.0,0.68,0.16'
def column(t,x,y,z,b,h,r=.13):
    # Vertical, full-bright falling key, ending immediately above its real note block.
    return ('summon minecraft:block_display %.3f %.3f %.3f '%(x,y,z)+
        '{Tags:["kg.beam","kg.v%d"],teleport_duration:11,block_state:"minecraft:%s",brightness:{block:15,sky:15},'% (t,b)+
        'transformation:{translation:[-%.3ff,0f,-%.3ff],scale:[%.3ff,%.3ff,%.3ff],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}'%(r,r,r*2,h,r*2))
def lightshow(notes):
    fx=defaultdict(list)
    # Map of the last requested end per cell avoids flicker on repeated attacks.
    rail=defaultdict(dict)
    def hold(start,key,block,ticks,base='air'):
        r=rail[key]
        for t in range(start,start+ticks):r[t]=block
        r.setdefault(start+ticks,base)
    def spray(t,x,y,z,c,count=4):
        fx[t].append('particle minecraft:dust{color:[%s],scale:1.55} %.2f %.2f %.2f 0.25 0.21 0.25 0 %d force'%(c,x,y,z,count))
    def flower(t,x,y,z,c,r=1):
        # Use silent particles, avoiding the explosion and launch sounds of rockets.
        fx[t].append('particle minecraft:firework %d %d %d 0 0 0 %.2f %d force'%(x,y,z,.265*r,round(58*r)))
        fx[t+2].append('particle minecraft:end_rod %d %d %d 0 0 0 %.3f %d force'%(x,y,z,.21*r,round(32*r)))
        for i in range(14):
            angle=i*math.tau/14+.07
            for step in (1,2,3):
                u=step*1.32*r
                spray(t+step*3,x+u*cos(angle),y+u*sin(angle)-.12*step,z+.2*sin(angle*3),c,3)
    for j,(t,k,e) in enumerate(events(notes)):
        b=e.b
        color,rgb=palette(b)
        if e.part=='lead':
            # The rail gives one position per pitch even when several notes share a tick.
            x=e.p-78
            h=4 if e.u==0 else 3 if e.u%4<.01 else 2
            for n in range(h):hold(t,(x,78+n,-36),color if n<h-1 else 'sea_lantern' if color!=ICE else WARM,7-n)
            ax,ay,az=k.x+.5,k.y+1.07,k.z+.5
            tag='@e[type=minecraft:block_display,tag=kg.v%d,limit=1]'%j
            keycolor={WARM:'yellow_concrete',ROSE:'pink_concrete',ICE:'diamond_block'}[color]
            hold(t,e.p,keycolor,min(9,max(3,round(e.d*20))),'up')
            fx[t-14].append(column(j,ax,ay+4.65,az,keycolor,min(2.7,.74+4.4*e.d),.177))
            fx[t-12].append('tp %s %.2f %.2f %.2f'%(tag,ax,ay,az))
            fx[t+1].append('kill '+tag)
            spray(t,ax,ay+.23,az,rgb,7)
            fx[t].append('particle minecraft:end_rod %.2f %.2f %.2f 0.07 0.12 0.07 0.03 3 force'%(ax,ay,az))
            # Emphasise the raised key change and the four hand slides.
            if b in (34,103,137,170) and e.d<.055:
                fx[t].append('particle minecraft:firework %.2f %.2f %.2f 0.1 0.05 0.1 0.09 5 force'%(ax,ay,az))
        elif e.part in ('right','left','swell'):
            fx[t].append('particle minecraft:electric_spark %.2f %.2f %.2f 0.17 0.21 0.17 0.012 3 force'%(k.x+.5,k.y+1.23,k.z+.5))
        elif e.part in ('kick','snare','bass'):
            s=-1 if e.part=='bass' else 1
            l=(e.p*3+b)%12 if e.part=='bass' else (b*4+int(e.u/4))%12
            for d in range(3 if e.part!='snare' else 2):
                hold(t+d//2,strip(s,(l+d)%12),ICE if s<0 else WARM,4,'cyan_terracotta' if s<0 else 'brown_terracotta')
        elif e.part=='crash':
            for s in [-1,1]:
                for k0 in range(12):
                    hold(t+k0,strip(s,k0),ROSE,5,'cyan_terracotta' if s<0 else 'brown_terracotta')
    for p,pt,sc,state in piano_keys():
        if p not in rail:continue
        sel='@e[type=minecraft:block_display,tag=kg.key%d,limit=1]'%p
        prev=None
        for t,ink in sorted(rail.pop(p).items()):
            if ink==prev:continue
            down=ink!='up'
            x,y,z=pt
            fx[t].append('data merge entity '+sel+' {block_state:"minecraft:%s",brightness:{sky:10,block:%d}}'%((ink if down else state),15 if down else 12))
            fx[t].append('tp '+sel+' '+angles((x,y-.11 if down else y,z)))
            prev=ink
    for key,lights in sorted(rail.items()):
        prev=None
        for t,b in sorted(lights.items()):
            if b!=prev:fx[t].append('setblock %d %d %d minecraft:%s'%(*key,b))
            prev=b
    for b in [1,9,19,35,43,67,71,79,87,104,112,136,138,146,154,162,166,169]:
        t=atbar(b)
        for s in (-1,1):
            fx[t].append('particle minecraft:end_rod %d 77 -24 0.62 1.1 0.48 0.125 30 force'%(s*17))
    for b in [19,71,87,138,154,169]:
        for s,c in ((-1,'0.19,0.94,1.0'),(1,'1.0,0.55,0.20')):
            flower(atbar(b),s*27,87,-29,c,.94)
            if b in (71,138,169):
                flower(atbar(b)+11,s*18,91,-24,'1.0,0.45,0.65',.72)
    # A quiet read of the moon and name once the last sliding note has decayed.
    for i,s in enumerate((1,-1,1,-1)):
        flower(4920+21*i,s*(24 if i<2 else 31),85 if i<2 else 93,-31 if i<2 else -40,
               '0.22,0.93,0.91' if s<0 else '1.0,0.64,0.22',1.25 if i<2 else .92)
    # Individual petals and tiny light specks, kept out of the centre of the keyboard.
    for t in range(0,5000,15):
        for s in (-1,1):
            fx[t].append('particle minecraft:cherry_leaves %d 81 -16 1.9 1.45 5 0 3 force'%(s*15))
    assert min(fx)>=0 and max(fx)<END
    print('Effects:',sum(map(len,fx.values())),'commands; busiest tick',max(map(len,fx.values())))
    return fx
