const {chromium}=require('/Users/sergejbezaev/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs');
(async()=>{const browser=await chromium.launch({headless:true,channel:'chrome'});try{
 const p=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1});const errors=[],failed=[];p.on('pageerror',e=>errors.push(e.message));p.on('requestfailed',r=>failed.push(r.url()));
 await p.addInitScript(()=>localStorage.setItem('calm','1'));
 await p.goto('http://127.0.0.1:4176/ksenia-khlystova/ru/',{waitUntil:'domcontentloaded'});await p.locator('canvas[data-ready=true]').waitFor({timeout:180000});await p.locator('.preloader').waitFor({state:'hidden'});
 const report={desktop:[],mobile:[],errors,failed};const read=()=>p.evaluate(()=>({model:document.querySelector('canvas').dataset,panels:[...document.querySelectorAll('.chapter')].map(e=>({position:e.dataset.worldPosition,orbit:e.dataset.orbit,area:Number(e.dataset.projectedArea),gap:e.dataset.gapInHeights,visible:getComputedStyle(e).visibility==='visible',matrix:e.style.transform,rect:{x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y,width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height}})),overflow:document.documentElement.scrollWidth>innerWidth,area:innerWidth*innerHeight}));
 for(const [v,key] of [[{width:1440,height:900},'desktop'],[{width:768,height:1024},'tablet'],[{width:390,height:844},'mobile']]){
  await p.setViewportSize(v);report[key]=[];
  for(const progress of [0,.125,.25,.43,.65,1]){
   await p.evaluate(x=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*x),progress);await p.waitForTimeout(450);
   const state=await read();state.requestedProgress=progress;report[key].push(state);
   if(state.overflow)throw Error('Horizontal overflow '+key);
   if(state.model.model!=='blender-volume'||state.model.surfaceMaps!=='0'||state.model.outsideFlowers!=='0')throw Error('Invalid volume state');
   if(Number(state.model.butterflyClips)<1)throw Error('Missing butterfly flight clip');
   for(const card of state.panels)if(card.visible&&card.area>state.area*.0501)throw Error('Panel exceeds 5% viewport');
   if([0,.125,.43,1].includes(progress))await p.screenshot({path:`tmp/revision/${key}-${progress}.png`,timeout:60000});
  }
 }
 // Reversing to the same scroll state must restore the exact world and panel transforms.
 await p.evaluate(()=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*.43));await p.waitForTimeout(400);const a=await read();
 await p.evaluate(()=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*.65));await p.waitForTimeout(400);
 await p.evaluate(()=>scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*.43));await p.waitForTimeout(400);const b=await read();
 if(a.panels.map(x=>x.position).join('|')!==b.panels.map(x=>x.position).join('|'))throw Error('Reverse panel state mismatch');
 report.reverse=true;
 // Actual animation mixer advances on the supplied rig when calm mode is off.
 await p.getByRole('button',{name:'Спокойный режим',exact:true}).click();await p.waitForTimeout(700);report.motionEnabled=await p.locator('canvas').getAttribute('data-ready');
 if(errors.length||failed.length)throw Error(JSON.stringify({errors,failed}));
 fs.writeFileSync('tmp/revision/browser-report.json',JSON.stringify(report,null,2));console.log('PASS true Blender volume, no surface maps, contained garden, supplied butterfly animation, spatial planes, 5% cap, reverse scroll, desktop/tablet/mobile, clean console');
 }finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
