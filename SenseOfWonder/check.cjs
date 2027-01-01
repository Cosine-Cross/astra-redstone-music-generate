const {chromium}=require('playwright'),assert=require('assert/strict'),{pathToFileURL}=require('url'),path=require('path')
;(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true,args:['--mute-audio','--disable-extensions','--disable-background-networking']})
 try{
 const p=await b.newPage(),errors=[]
 p.setDefaultTimeout(20000)
 await p.addInitScript(()=>{
   window.starts=[]
   const start=AudioBufferSourceNode.prototype.start
   AudioBufferSourceNode.prototype.start=function(...args){window.starts.push(args);return start.apply(this,args)}
 })
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto(pathToFileURL(path.join(__dirname,'交付','同步校对.html')).href)
 await p.waitForFunction(()=>audio.every(a=>a.readyState>=2))
 assert(await p.evaluate(()=>audio.every(a=>Math.abs(a.duration-186.067)<.09)&&log.length===71))
 await p.click('#prev');assert(await p.evaluate(()=>time>173))
 await p.click('#next');assert(await p.evaluate(()=>time>10&&time<13))
 await p.click('#unclear')
 await p.click('#fast button:last-child')
 await p.waitForFunction(()=>playing&&loop===128&&time>172&&rate===.5&&armed&&nodes.length===6)
 assert(await p.evaluate(()=>new Set(starts.slice(-6).map(x=>x.join('/'))).size===1&&nodes.every(n=>n.context===clock&&n.buffer.numberOfChannels===1)))
 await p.click('#mix article:first-child button')
 await p.click('#mix article:nth-child(2) button')
 assert(await p.evaluate(()=>audio[1].volume===1&&audio[2].volume===0))
 await p.waitForTimeout(1000)
 assert(await p.evaluate(()=>gains[2].gain.value<.01&&gains[0].gain.value>.99&&time>origin+.25))
 await p.click('#slow')
 await p.waitForFunction(()=>armed&&rate===1&&nodes.length===6)
 assert(await p.evaluate(()=>new Set(starts.slice(-6).map(x=>x.join('/'))).size===1&&nodes.every(n=>n.context===clock&&n.buffer.numberOfChannels===2)))
 await p.click('#reset')
 await p.keyboard.press('b');assert(await p.evaluate(()=>mode===5))
 await p.keyboard.press('b');assert(await p.evaluate(()=>mode===4))
 for(let i of [1,2,3,4,5,6,0]){
   await p.locator('#modes button').nth(i).click()
   await p.waitForFunction(i=>mode===i&&(i?current().every(a=>!a.paused):armed)&&time>172,i)
 }
 for(let width of [390,1280]){
  await p.setViewportSize({width,height:860})
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 assert.deepEqual(errors,[])
 console.log('PASS 12 files, six stems, 71 points, multi-solo, A/B, loop, layout')
 }finally{await b.close()}
})()
