/* 真言品茗杯 · 运行时验收：三档截图 / HUD / 移动端 / 控制台 */
const puppeteer = require('puppeteer');
const fs = require('fs'), path = require('path');
const ROOT = path.dirname(__dirname);
const HTML = 'file://' + path.join(ROOT, 'assets/真言品茗杯_展开线稿三维.html');
(async () => {
  const browser = await puppeteer.launch({args:['--no-sandbox','--disable-setuid-sandbox']});
  const page = await browser.newPage();
  const errs=[]; page.on('console',m=>{if(m.type()==='error')errs.push(m.text());});
  page.on('pageerror',e=>errs.push(String(e)));
  await page.setViewport({width:1440,height:900});
  await page.goto(HTML,{waitUntil:'load'});
  await new Promise(r=>setTimeout(r,600));
  const modes=['solid','wire','unfold','pair','topo4'];
  for(const m of modes){
    await page.click(`[data-m="${m}"]`);
    await new Promise(r=>setTimeout(r,350));
    await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_'+m+'.png')});
  }
  const hud=await page.$eval('#hud',e=>e.innerText);
  const foot=await page.$eval('#foot',e=>e.innerText);
  // 磨砂高亮 + 参考衬底
  await page.click('[data-m="solid"]');await page.click('#bM');await page.click('#bRef');
  await new Promise(r=>setTimeout(r,300));
  await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_matte.png')});
  // 判据面板
  await page.click('#bPanel');
  const panel=await page.$eval('#panel',e=>e.innerText);
  // 移动端
  await page.setViewport({width:390,height:844});
  await new Promise(r=>setTimeout(r,300));
  const mob=await page.evaluate(()=>({sw:document.documentElement.scrollWidth,iw:innerWidth,
    foot:document.getElementById('foot').textContent}));
  await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_mobile.png')});
  const out={modes,hud,foot,panel_n:panel.length,has_matte:panel.includes('手持弧'),
    has_seam:panel.includes('接缝'),has_haptic:panel.includes('手感几何'),
    has_pair:panel.includes('双杯并置'),has_topo4:panel.includes('完整拓扑四视图'),mobile:{sw:mob.sw,iw:mob.iw,overflow:mob.sw>mob.iw},errors:errs};
  fs.writeFileSync(path.join(ROOT,'assets/verify.json'),JSON.stringify(out,null,1));
  console.log('VERIFY',JSON.stringify(out,null,1));
  await browser.close();
  if(errs.length||mob.sw>mob.iw)process.exit(1);
})();
