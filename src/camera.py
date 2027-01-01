"""A self-contained camera for the repeater score. No musical triggers in this pack."""
from sequencer import *
def camera(path,ticks):
    # The starter is at z=0, the first pair of staves at z=-19, first pulse at t=26.
    # Placing the camera 11 to 12 blocks behind the sounding note gives a 40 degree view.
    t_end=min(5110,ticks)+26
    final=min(ticks,4930)+26
    files={}
    def fn(key,commands):
        a='\n'.join(commands)+'\n'
        assert not any(word in a for word in ['setblock','fill ','clone ','playsound','schedule ','note_block','redstone_block'])
        files['data/scroll/function/'+key+'.mcfunction']=a
    files['pack.mcmeta']=J({'pack':{'description':'红石长卷 · 自动跟随镜头和进度显示','min_format':[129,0],'max_format':[129,0]}})
    for k in ('load','tick'):files[f'data/minecraft/tags/function/{k}.json']=J(dict(values=['scroll:'+k]))
    fn('load',['scoreboard objectives add kg dummy',
               'scoreboard players add #clock kg 0','scoreboard players add #run kg 0',
               'scoreboard players add #view kg 0','scoreboard players add #pos kg 0',
               'bossbar add scroll:time '+J(label('KAGUYA    /    红石长卷    ·    BlackY',GOLD)),
               'bossbar set scroll:time color yellow',f'bossbar set scroll:time max {t_end}',
               'execute if score #run kg matches 0 run bossbar set scroll:time visible false'])
    fn('tick',['execute if score #run kg matches 0 as @a[tag=!scroll.ready] run function scroll:welcome',
               'execute if score #run kg matches 0 if block 0 66 0 minecraft:polished_blackstone_button[powered=true] run function scroll:start',
               'execute if score #run kg matches 1 run function scroll:move'])
    fn('welcome',['tag @s add scroll.ready','tp @s 0.5 66 3.5 180 18',
                  'tellraw @s '+J(label('  KAGUYA    /    中继器演奏    ·    右击金色台座上的黑色按钮。',GOLD)),
                  'tellraw @s '+J(label('  镜头随红石脉冲前进。需要暂停时按 Esc，曲终自动回到月台。',CYAN)),
                  'title @s actionbar '+J(label('金色台座  ·  右击按钮开始  /  镜头将自动前进',GOLD))])
    fn('start',['scoreboard players set #run kg 1','scoreboard players set #clock kg 0',
                'scoreboard players set #view kg 3','bossbar set scroll:time players @a','bossbar set scroll:time visible true',
                line('双路校频    ·    准备出发',CYAN)])
    # Only the camera and UI are computed here. The redstone signal propagates on its own.
    fn('camera',['$tp @a 0.5 77 $(z) 180 36'])
    move=[]
    for i in range(1,12):
        move.append(f'execute if score #clock kg matches {i} run tp @a 0.5 {66+i} 3 180 {18+round(18*i/11)}')
    move += [f'execute if score #clock kg matches 12..{final} run scoreboard players remove #view kg 1',
              'execute store result storage scroll:live camera.z int 1 run scoreboard players get #view kg',
              'execute if score #clock kg matches 12.. run function scroll:camera with storage scroll:live camera',
              'execute store result bossbar scroll:time value run scoreboard players get #clock kg']
    for b,title in chapters:
        ti=atbar(b)+26
        if ti>=t_end:continue
        move.append(f'execute if score #clock kg matches {ti} run '+line(tm(atbar(b)/20)+'   /   '+title,CYAN if b in [51,121,138] else GOLD))
    if ticks>5000:
        move+=[f'execute if score #clock kg matches {final} run '+line('KAGUYA   /   BlackY    ·    终',GOLD),
               f'execute if score #clock kg matches {t_end-57} run '+line('即将回到出发台',CYAN)]
    move+=['scoreboard players add #clock kg 1',
           f'execute if score #clock kg matches {t_end}.. run function scroll:finish']
    fn('move',move)
    fn('finish',['bossbar set scroll:time visible false','scoreboard players set #run kg 0',
                 'tp @a 0.5 66 3.5 180 18',
                 'scoreboard players set #clock kg 0',
                 line('到达出发台   ·   右击按钮可再次演奏',CYAN)])
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v.encode('utf8'))
