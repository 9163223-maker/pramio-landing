// Actual PHP fixture created by test_cms_render.sh before media reset.
// Both server-rendered no-JS and static-host JS fallback use the same plan.
const assert=require('node:assert/strict');
const {chromium,webkit}=require(process.env.TK_PLAYWRIGHT_MODULE||'playwright');
const engine=process.env.TK_CMS_BROWSER_ENGINE||process.env.TK_QA_ENGINE||'chromium';
if(!['chromium','webkit'].includes(engine))throw Error('Unsupported browser engine');
const live='http://127.0.0.1:8776/TK-Group/',fallback='http://127.0.0.1:8777/TK-Group/';
const route='en/products/wheat-3/';
async function checkProduct(page){
 await page.locator('[data-cms-field="title"]').filter({hasText:'QA H1 <script>alert(1)</script>'}).waitFor();
 assert.equal(await page.locator('[data-cms-field="description"]').textContent(),'QA lead & "quote"');
 assert.equal(await page.locator('[data-cms-field="spec_0"]').textContent(),'QA spec <b>data</b>');
 assert.equal(await page.title(),'QA SEO <script>alert(2)</script>');
 assert.equal(await page.locator('meta[property="og:title"]').getAttribute('content'),'QA SEO <script>alert(2)</script>');
 const img=page.locator('img[data-cms-field="photo"]');
 assert.equal(await img.getAttribute('alt'),'QA ALT "quoted"');assert.equal(await img.getAttribute('srcset'),null);
 const src=await img.getAttribute('src');assert.match(src,/^\/TK-Group\/media.php\?id=[a-f0-9]{40}$/);
 const a=page.locator('[data-cms-field="document"] a');assert.ok(await a.isVisible());assert.equal(await a.textContent(),'QA PDF & details');
 const href=await a.getAttribute('href');assert.match(href,/^\/TK-Group\/media.php\?id=[a-f0-9]{40}$/);
 const response=await page.request.get(new URL(href,page.url()).href);assert.equal(response.status(),200);assert.equal(response.headers()['content-type'],'application/pdf');
 const photo=await page.request.get(new URL(src,page.url()).href);assert.equal(photo.status(),200);assert.equal(photo.headers()['content-type'],'image/png');
}
(async()=>{
 const options={headless:true,...(engine==='chromium'?{...(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{}),args:['--no-sandbox','--disable-dev-shm-usage']}: {})};
 const browser=await (engine==='chromium'?chromium:webkit).launch(options);
 try{
  const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
  const p=await nojs.newPage();let calls=0;p.on('request',r=>{if(r.url().includes('/content.php?'))calls++});
  await p.goto(live+route);await checkProduct(p);assert.equal(calls,0);
  assert.equal(await p.locator('html').getAttribute('data-cms-rendered'),'1');
  await p.goto(live+'en/markets/india/');assert.equal(await p.locator('[data-cms-field="route_note"]').textContent(),'QA route <em>indicative</em>');assert.ok(await p.locator('[data-cms-field="route_note"]').isVisible());
  await p.goto(live+'en/about/');assert.ok(await p.locator('[data-cms-field="document"] a').isVisible());
  await nojs.close();
  const ctx=await browser.newContext({viewport:{width:390,height:844}});const q=await ctx.newPage();let calls2=0;q.on('request',r=>{if(r.url().includes('/content.php?'))calls2++});
  await q.goto(live+route);await checkProduct(q);assert.equal(calls2,0);
  await q.goto(fallback+route);await checkProduct(q);assert.equal(calls2,1);
  assert.equal(await q.locator('html').getAttribute('data-cms-rendered'),null);
  await ctx.close();
  console.log(engine+' actual CMS no-JS raw HTML, media, server skip and static-host fallback PASS');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
