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
  const modes=['solid','wire','unfold','pair','topo4','wire3d','rim'];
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
  // ⑥ 自由旋转交互实测：读 yaw/pitch，拖拽后必须变化；F 切完整/抽稀；R 自转
  await page.click('[data-m="wire3d"]');
  await new Promise(r=>setTimeout(r,200));
  const before=await page.evaluate(()=>({yaw:window.yaw,pitch:window.pitch,full:window.wireFull,
    edges:window.wireFull?G.topo_edges.edges.length:G.topo.length}));
  await page.mouse.move(700,450);await page.mouse.down();
  await page.mouse.move(880,380,{steps:8});await page.mouse.up();
  await new Promise(r=>setTimeout(r,200));
  const after=await page.evaluate(()=>({yaw:window.yaw,pitch:window.pitch}));
  await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_wire3d_rotated.png')});
  await page.click('#bFull');
  const sparse=await page.evaluate(()=>({full:window.wireFull,edges:window.wireFull?G.topo_edges.edges.length:G.topo.length}));
  await page.click('#bM');await new Promise(r=>setTimeout(r,150));
  await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_wire3d_sparse_matte.png')});
  await page.click('#bM');await page.click('#bFull');
  await page.click('#bCull');await new Promise(r=>setTimeout(r,250));
  const cull=await page.evaluate(()=>({cull:window.cull}));
  await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_wire3d_cull.png')});
  await page.click('#bCull');
  await page.click('#bSpin');await new Promise(r=>setTimeout(r,400));
  const spinning=await page.evaluate(()=>window.spin);
  await page.click('#bSpin');
  await page.click('#bContour');await new Promise(r=>setTimeout(r,200));
  const contour=await page.evaluate(()=>window.showContour);
  await page.click('[data-m="solid"]');await new Promise(r=>setTimeout(r,200));
  await page.screenshot({path:path.join(ROOT,'docs/screenshots/shot_contour.png')});
  await page.click('#bContour');
  const rot= {dyaw:+(after.yaw-before.yaw).toFixed(4),dpitch:+(after.pitch-before.pitch).toFixed(4),
    full_edges:before.edges,sparse_edges:sparse.edges,spinning,culled:cull.cull,contour};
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
    has_pair:panel.includes('双杯并置'),has_topo4:panel.includes('完整拓扑四视图'),has_wire3d:panel.includes('线稿三维'),has_rim:panel.includes('杯口复刻'),has_contour:panel.includes('圆弧卷边'),rot,mobile:{sw:mob.sw,iw:mob.iw,overflow:mob.sw>mob.iw},errors:errs};
  fs.writeFileSync(path.join(ROOT,'assets/verify.json'),JSON.stringify(out,null,1));
  console.log('VERIFY',JSON.stringify(out,null,1));
  await browser.close();
  if(errs.length||mob.sw>mob.iw)process.exit(1);
})();
