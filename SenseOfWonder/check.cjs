const {chromium}=require('playwright'),assert=require('assert/strict'),{pathToFileURL}=require('url'),path=require('path')
;(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true,args:['--mute-audio','--disable-extensions','--disable-background-networking']})
 try{
 const p=await b.newPage(),errors=[]
 p.setDefaultTimeout(5000)
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto(pathToFileURL(path.join(__dirname,'交付','同步校对.html')).href)
 for(let j of [1,2,3,4,6,5]){
  await p.keyboard.press(String(j))
  await p.waitForFunction(()=>ready&&player.readyState>=2)
  assert(Math.abs(await p.evaluate(()=>player.duration)-186.067)<.1)
 }
 await p.click('#back')
 assert(await p.evaluate(()=>pos>173&&audit.length===106))
 await p.click('#forward')
 await p.keyboard.press('a')
 await p.waitForFunction(()=>ready&&idx===0&&pos>9&&pos<10)
 await p.click('#fast button:last-child')
 await p.waitForFunction(()=>live&&repeat===128&&rate===.5&&pos>172)
 await p.click('#go');await p.click('#slow');await p.click('#loop')
 await p.evaluate(()=>jump(30))
 await p.click('#check');await p.click('#slow');await p.click('#loop');await p.click('#go')
 await p.waitForFunction(()=>live&&pos>15&&player.playbackRate===.5&&repeat>=0)
 await p.keyboard.press('1')
 await p.waitForFunction(()=>ready&&pos>15&&!player.paused)
 for(let width of [390,1280]){
  await p.setViewportSize({width,height:860})
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 assert.deepEqual(errors,[])
 console.log('PASS 6 tracks, 106 point navigation, fast loops, seek, playback, speed, layout')
 }finally{await b.close()}
})()
