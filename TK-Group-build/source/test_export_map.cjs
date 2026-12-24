// R008 targeted browser contract for actual geographic points, filters and WebGL/SVG fallback.
const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const engine=process.env.TK_QA_ENGINE||'chromium';
const base=process.env.TK_QA_BASE||'http://127.0.0.1:8765/TK-Group/';
if(!['chromium','webkit'].includes(engine)||!/^http:\/\/(?:127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('Local QA only');
const report=[];
(async()=>{
  const browser=await (engine==='chromium'?chromium:webkit).launch(engine==='chromium'?{headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}:{headless:true});
  try{
    for(const [lang,width,disabled] of [...['en','ru','fa','hi','id','vi','ar'].map(l=>[l,390,false]), ['en',1440,false],['ar',1440,false],['en',390,true],['ar',1440,true]]){
      const context=await browser.newContext({viewport:{width,height:844},reducedMotion:'reduce'});
      if(disabled)await context.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...rest){if(kind==='webgl'||kind==='experimental-webgl'||kind==='webgl2')return null;return original.call(this,kind,...rest)}});
      const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
      const res=await page.goto(base+lang+'/logistics/',{waitUntil:'domcontentloaded'});assert.equal(res.status(),200);
      const box=page.locator('[data-export-map]'),stage=box.locator('.export-map-stage');
      await stage.scrollIntoViewIfNeeded();await page.waitForTimeout(400);
      assert.equal(await box.locator('[data-map-route]').count(),13);
      // Geographic source coordinates match the same projection, particularly Far East.
      for(const [id,x,y] of [['saint-petersburg',106.8,32.2],['novorossiysk',151.6,96],['vladivostok',716.3,102.7],['astara',218.2,122.4],['galaba',328.6,127.4]]){
        const p=box.locator('[data-map-route="'+id+'"]');
        assert(Math.abs(Number(await p.getAttribute('cx'))-x)<1,id+' longitude');
        assert(Math.abs(Number(await p.getAttribute('cy'))-y)<1,id+' latitude');
        assert.equal(await p.getAttribute('role'),'button');assert.equal(await p.getAttribute('tabindex'),'0');assert(await p.getAttribute('aria-label'));
      }
      assert.equal(await box.locator('polyline,path.route').count(),0);
      assert.equal(await box.locator('.export-filters').isVisible(),true);
      assert.equal(await stage.evaluate(e=>e.dataset.renderer),disabled?'svg':engine==='chromium'?'webgl':await stage.evaluate(e=>e.dataset.renderer));
      const renderer=await stage.evaluate(e=>({kind:e.dataset.renderer,canvasVisible:!e.querySelector('.export-map-gl').hidden,baseOpacity:getComputedStyle(e.querySelector('.land')).opacity,canvasSize:[e.querySelector('.export-map-gl').width,e.querySelector('.export-map-gl').height]}));
      if(renderer.kind==='webgl'){
        assert.equal(renderer.canvasVisible,true);assert.equal(renderer.baseOpacity,'0');assert(renderer.canvasSize.every(x=>x>0));
        const pixels=await stage.locator('.export-map-gpu').evaluate(c=>{
          const gl=c.getContext('webgl'), w=gl.drawingBufferWidth,h=gl.drawingBufferHeight, values=[];
          for(const y of [1,Math.floor(h*.06),Math.floor(h*.25),Math.floor(h*.5),h-2]){
            for(const x of [2,Math.floor(w*.4),w-3]){
              const v=new Uint8Array(4);gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,v);values.push([...v]);
            }
          }
          return {preserved:gl.getContextAttributes().preserveDrawingBuffer,values};
        });
        assert(pixels.preserved,'static WebGL buffer must survive compositor scroll');
        assert(pixels.values.every(p=>p[1]>10&&p[3]===255),'black/cleared framebuffer row');
        const presentation=await stage.locator('.export-map-gl').evaluate(c=>{
          const ctx=c.getContext('2d'),w=c.width,h=c.height,values=[];
          for(const y of [1,Math.floor(h*.06),Math.floor(h*.25),Math.floor(h*.5),h-2]){
            for(const x of [2,Math.floor(w*.4),w-3])values.push([...ctx.getImageData(x,y,1,1).data]);
          }
          return values;
        });
        assert(presentation.every(p=>p[1]>10&&p[3]===255),'black/cleared visible canvas row');
      }
      else {assert.equal(renderer.kind,'svg');assert.equal(renderer.canvasVisible,false);assert.equal(renderer.baseOpacity,'1');}
      const labelClips=await stage.locator('svg').evaluate(svg=>{const b=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].filter(el=>{const r=el.getBBox();return r.x<b.x-0.5||r.y<b.y-0.5||r.x+r.width>b.x+b.width+0.5||r.y+r.height>b.y+b.height+0.5}).map(e=>e.textContent)});
      assert.deepEqual(labelClips,[],lang+'/'+width+' label clipping');
      await box.locator('[data-map-filter=ports]').click();
      assert.equal(await box.locator('[data-map-panel=ports]').isVisible(),true);
      assert.equal(await box.locator('[data-map-panel=land]').isVisible(),false);
      assert.equal(await box.locator('[data-map-panel=markets]').isVisible(),false);
      assert.equal(await box.locator('[data-map-route]:visible').count(),3);
      const vl=box.locator('[data-map-route=vladivostok]');await vl.focus();await page.keyboard.press('Enter');
      assert.equal(await box.locator('[data-route=vladivostok]').getAttribute('aria-pressed'),'true');
      assert.equal(await box.locator('.mapdetail').textContent(),await box.locator('[data-route=vladivostok]').getAttribute('data-detail'));
      await box.locator('[data-map-filter=land]').click();
      assert.equal(await box.locator('[data-map-route]:visible').count(),4);
      assert.equal(await box.locator('[data-map-panel=ports]').isVisible(),false);
      await box.locator('[data-route=astara]').click();const ast=await box.locator('.mapdetail').textContent();
      assert.equal(ast,await box.locator('[data-route=astara]').getAttribute('data-detail'));
      await box.locator('[data-route=galaba]').click();const gal=await box.locator('.mapdetail').textContent();
      assert.equal(gal,await box.locator('[data-route=galaba]').getAttribute('data-detail'));assert.notEqual(ast,gal);
      assert.equal(await box.locator('[data-route][aria-pressed=true]').count(),1);
      await box.locator('[data-map-filter=all]').click();assert.equal(await box.locator('[data-map-route]:visible').count(),13);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1),true);
      assert.deepEqual(errors,[]);
      if(process.env.TK_QA_MAP_SCREENSHOT&&lang==='en'&&width===1440&&!disabled){await box.screenshot({path:process.env.TK_QA_MAP_SCREENSHOT});}
      await page.goto(base+lang+'/products/',{waitUntil:'domcontentloaded'});
      assert.equal(await page.locator('[src*="export-map.js"],[href*="export-map.css"],[data-export-map]').count(),0);
      if(!disabled&&renderer.kind==='webgl'&&lang==='en'&&width===390){
        // Context loss should switch immediately to semantic SVG; filter controls remain functional.
        await page.goto(base+lang+'/logistics/',{waitUntil:'domcontentloaded'});
        const revisit=page.locator('.export-map-stage');await revisit.scrollIntoViewIfNeeded();await page.waitForTimeout(300);
        await revisit.locator('.export-map-gpu').evaluate(c=>c.dispatchEvent(new Event('webglcontextlost',{cancelable:true})));
        assert.equal(await revisit.evaluate(e=>e.dataset.renderer),'svg');
        assert.equal(await revisit.locator('.export-map-gl').isVisible(),false);
        await page.locator('[data-route=novorossiysk]').click();
        assert.equal(await page.locator('[data-route=novorossiysk]').getAttribute('aria-pressed'),'true');
      }
      report.push({lang,width,webglDisabled:disabled,renderer,points:13,filters:'PASS',keyboard:'PASS',noRouteInvented:'PASS',labelClips:0,nonMapAssets:0});await context.close();
    }
    console.log(JSON.stringify({engine,pass:report.length,results:report},null,2));
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
