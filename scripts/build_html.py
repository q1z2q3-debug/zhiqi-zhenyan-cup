# -*- coding: utf-8 -*-
"""真言品茗杯 · 单文件零外链 3D 页面：三档（展开 / 线稿 / 三维）+ 磨砂触感区。

借上游「三档视图（展开／线稿／三维）」「几何交给程序，写意交给模型」
「铭文只许叠加」「接缝比可复算」口径。输出 assets/真言品茗杯_展开线稿三维.html。
"""
import json, os, sys, base64, io, math
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, REF

G = json.load(open(os.path.join(ASSETS, "geom.json")))
M = json.load(open(os.path.join(ASSETS, "cup_measure.json")))
OUT = os.path.join(ASSETS, "真言品茗杯_展开线稿三维.html")

def b64(path, size):
    im = Image.open(path).convert("RGB"); im.thumbnail(size, Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
IMG = {
    "line": b64(os.path.join(REF, "CMP_20261214214515352_4109f752.jpeg"), (760, 1680)),
    "photo": b64(os.path.join(REF, "CMP_20261214215028190_d18edafc.png"), (720, 1600)),
}
# 精简内联几何：坐标保留 5 位
V = [[round(q[0], 5), round(q[1], 5), round(q[2], 5)] for q in G["verts"]]
D = dict(V=V, faces=G["faces"], topo=G["topo"], matte=G["matte_faces"],
         matteuv=G["matte_uv"], seg=G["seg"], N=G["N"],
         inscriptions=G["inscriptions"], profile50=G["profile_50"],
         theta_h=G["matte"]["theta_h"], y_h=G["matte"]["y_h"], y_c=G["matte"]["y_c"],
         r_mean=G["r_mean"], seam=G["seam_theta"],
         meta=dict(V=G["V"], F=G["F"], E=G["E"], chi=G["chi"], genus=G["genus"],
                   BND=G["BND"], ZERO=G["ZERO"], matte_n=len(G["matte_faces"]),
                   rad_res=G["matte"]["radial_residual"],
                   selfcheck=G["selfcheck"], measure=M["measure"], ev=M["photo_evidence"]))

TPL = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=5"><title>真言（咒）品茗杯 · 展开／线稿／三维</title>
<style>
:root{--paper:#f8f5ec;--ink:#33322f;--ink2:#78746b;--line:#d9d2c0;--acc:#a8482f;--blue:#3a607a}
*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;background:var(--paper);color:var(--ink);
 font-family:"Noto Serif CJK SC","Songti SC","WenQuanYi Micro Hei",serif;-webkit-font-smoothing:antialiased;overscroll-behavior:none}
#cv{display:block;width:100%;height:100%;touch-action:none}
#top{position:fixed;top:0;left:0;right:0;padding:10px 12px;display:flex;gap:6px;flex-wrap:wrap;
 background:rgba(248,245,236,.92);border-bottom:1px solid var(--line);z-index:5}
button{font:inherit;font-size:12px;padding:6px 10px;border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:3px;cursor:pointer}
button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
#hud{position:fixed;left:12px;bottom:46px;font-size:12px;color:var(--ink2);max-width:76vw;line-height:1.6;
 background:rgba(248,245,236,.86);padding:6px 9px;border-left:2px solid var(--acc);z-index:4}
#foot{position:fixed;bottom:0;left:0;right:0;padding:8px 12px;font-size:11px;color:var(--ink2);
 background:rgba(248,245,236,.94);border-top:1px solid var(--line);z-index:5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#panel{position:fixed;right:10px;top:64px;width:min(330px,86vw);max-height:70vh;overflow:auto;
 background:rgba(248,245,236,.97);border:1px solid var(--line);padding:14px;font-size:12px;line-height:1.8;display:none;z-index:6}
#panel h3{margin:0 0 8px;font-size:15px}#panel table{width:100%;border-collapse:collapse;font-size:11px}
#panel td{border-bottom:1px solid var(--line);padding:3px 2px;vertical-align:top}
</style></head><body>
<canvas id="cv"></canvas>
<div id="top">
 <button data-m="solid" class="on">① 三维釉面</button><button data-m="wire">② 线稿三视</button>
 <button data-m="unfold">③ 展开长卷</button><button id="bRef">P 参考衬底</button>
 <button id="bM">M 磨砂高亮</button><button id="bPanel">? 判据与口径</button>
</div>
<div id="hud"></div><div id="foot"></div><div id="panel"></div>
<script>
var G=__GEO__, IMG=__IMG__;
var cv=document.getElementById('cv'),ctx=cv.getContext('2d');
var W=0,H=0,DPR=Math.min(devicePixelRatio||1,2);
function resize(){W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);}
addEventListener('resize',resize);resize();
var mode='solid',yaw=0,pitch=.10,zoom=1,spin=false,showRef=false,hiMatte=false,showPanel=false,cup='R';
var IMGEL={};for(var k in IMG){var im=new Image();im.src=IMG[k];IMGEL[k]=im;}
var INK='#33322f',INK2='#78746b',LINE='#d9d2c0',ACC='#a8482f',BLUE='#3a607a';

/* ---- 展开列纹理：确定性釉纹，供接缝比可复算（上游口径：首末列差÷邻列中位差） ---- */
function unfoldCols(n){var a=[];
 for(var x=0;x<n;x++){var s=0;for(var y=0;y<24;y++){
  var th=2*Math.PI*x/n;
  s+=Math.sin(th+y*.19)*.5+Math.sin(3*th+y*.07)*.30+Math.sin(7*th-y*.11)*.20;
 }a.push(s/24);}return a;}
function seamRatio(){var c=unfoldCols(256),d=[];
 for(var i=0;i<255;i++)d.push(Math.abs(c[i]-c[i+1]));
 var sorted=d.slice().sort(function(a,b){return a-b;});
 var med=sorted[Math.floor(sorted.length/2)];
 var first=Math.abs(c[0]-c[255]);
 return {ratio:med>1e-9?first/med:0,first:first,med:med};}
var SR=seamRatio();

/* ---- 三维软光栅：同一封闭曲面 + 磨砂面片分区（非镂空） ---- */
function rot(p){var cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 var x=p[0]*cy+p[2]*sy,z=-p[0]*sy+p[2]*cy,y=p[1]*cp-z*sp,zz=p[1]*sp+z*cp;
 return [x,y,zz];}
function proj(p){var s=Math.min(W,H)*.40*zoom;return [W/2+p[0]*s,H/2+24-p[1]*s*.95,p[2]];}
function drawSolid(){
 var rp=G.V.map(rot),P=rp.map(proj),fs=G.faces;
 var mf={};G.matte.forEach(function(i){mf[i]=1;});
 var arr=[];
 for(var i=0;i<fs.length;i++){var f=fs[i],a=rp[f[0]],b=rp[f[1]],c=rp[f[2]];
  var n=[(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),
         (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),
         (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])];
  var L=Math.hypot(n[0],n[1],n[2])||1;n=[n[0]/L,n[1]/L,n[2]/L];
  var depth=(a[2]+b[2]+c[2])/3,lam=Math.max(0,n[0]*.42+n[1]*.66+n[2]*.55);
  if(n[2]<-0.02)continue; /* 背面剔除 */
  arr.push([depth,i,lam]);}
 arr.sort(function(x,y){return x[0]-y[0];});
 for(var j=0;j<arr.length;j++){var i=arr[j][1],lam=arr[j][2],f=fs[i];
  var matte=mf[i]===1;
  /* 磨砂哑光：按椭圆归一距离柔和淡出，避免硬边深块被误读成开孔 */
  var t=1.0;
  if(matte){var uv=G.matteuv[G.matte.indexOf(i)];
   if(uv)t=Math.max(0,1-Math.sqrt((uv[0]/G.theta_h)*(uv[0]/G.theta_h)
        +((uv[1]-G.y_c)/G.y_h)*((uv[1]-G.y_c)/G.y_h)));}
  var v=matte?(0.80+lam*.16-t*.14):(.82+lam*.18);
  var rgb=matte?[Math.round(236*v-t*(26+lam*9)),Math.round(233*v-t*(27+lam*9)),Math.round(226*v-t*(30+lam*9))]
               :[Math.round(246*v),Math.round(243*v),Math.round(237*v)];
  ctx.fillStyle='rgb('+Math.min(255,rgb[0])+','+Math.min(255,rgb[1])+','+Math.min(255,rgb[2])+')';
  ctx.beginPath();ctx.moveTo(P[f[0]][0],P[f[0]][1]);
  for(var q=1;q<f.length;q++)ctx.lineTo(P[f[q]][0],P[f[q]][1]);
  ctx.closePath();ctx.fill();
  if(hiMatte&&matte){ctx.strokeStyle='rgba(168,72,48,.10)';ctx.lineWidth=.35;ctx.stroke();}
 }
 /* 铭文只作叠加层：取杯身正面曲面点投影后落字，随视角移动 */
 ctx.fillStyle='#2a3f73';ctx.textAlign='center';
 ctx.font=Math.round(Math.min(W,H)*.020)+'px "WenQuanYi Micro Hei",serif';
 [['大神咒',.84],['唵嘛呢叭咪吽',.16]].forEach(function(o){
  var t=o[1],r=0;
  for(var i=0;i<G.profile50.length;i++)if(G.profile50[i][0]<=t)r=G.profile50[i][1];
  var p=proj(rot([0,t,r+0.004]));
  ctx.fillText(o[0],p[0],p[1]);
 });
 ctx.textAlign='left';
}
/* ---- 线稿三视：拓扑抽稀边正交派生 ---- */
function drawWire(){
 var views=[['正视 FRONT',function(q){return[q[0],q[1]];}],['侧视 SIDE',function(q){return[q[2],q[1]];}],
            ['俯视 TOP',function(q){return[q[0],q[2]];}]];
 var bw=(W-40)/3;
 for(var k=0;k<3;k++){var pr=views[k][1],ox=20+k*bw;
  ctx.strokeStyle=LINE;ctx.lineWidth=1;ctx.strokeRect(ox,90,bw-10,H-190);
  ctx.fillStyle=INK;ctx.font='14px "WenQuanYi Micro Hei",serif';ctx.textAlign='center';
  ctx.fillText(views[k][0],ox+(bw-10)/2,112);
  var pts=G.V.map(pr),xa=Math.min.apply(null,pts.map(function(q){return q[0];})),
   xb=Math.max.apply(null,pts.map(function(q){return q[0];})),
   ya=Math.min.apply(null,pts.map(function(q){return q[1];})),
   yb=Math.max.apply(null,pts.map(function(q){return q[1];}));
  var s=Math.min((bw-50)/(xb-xa),(H-250)/(yb-ya)),cx=ox+(bw-10)/2,cy=90+(H-190)/2;
  var P=pts.map(function(q){return[cx+q[0]*s,cy-q[1]*s];});
  /* 磨砂面片淡影 */
  ctx.fillStyle=hiMatte?'rgba(168,72,48,.16)':'rgba(142,139,131,.20)';
  G.matte.forEach(function(fi){var f=G.faces[fi];ctx.beginPath();ctx.moveTo(P[f[0]][0],P[f[0]][1]);
   for(var q=1;q<f.length;q++)ctx.lineTo(P[f[q]][0],P[f[q]][1]);ctx.closePath();ctx.fill();});
  ctx.strokeStyle='rgba(58,96,122,.42)';ctx.lineWidth=.7;ctx.beginPath();
  G.topo.forEach(function(e){ctx.moveTo(P[e[0]][0],P[e[0]][1]);ctx.lineTo(P[e[1]][0],P[e[1]][1]);});ctx.stroke();
 }ctx.textAlign='left';
}
/* ---- 展开长卷：弧长 UV + 铭文叠加层 + 磨砂椭圆 ---- */
function drawUnfold(){
 var x0=30,y0=110,uw=W-60,uh=Math.min(H-230,uw*.42);
 ctx.fillStyle='#fbf9f2';ctx.fillRect(x0,y0,uw,uh);
 ctx.strokeStyle=LINE;ctx.lineWidth=1;ctx.strokeRect(x0,y0,uw,uh);
 /* 确定性釉纹列 */
 var c=unfoldCols(256);
 for(var i=0;i<256;i++){var v=(c[i]+1)/2;ctx.fillStyle='rgba(58,96,122,'+(0.012+v*0.014).toFixed(4)+')';
  ctx.fillRect(x0+uw*i/256,y0,uw/256+.6,uh);}
 /* 磨砂椭圆（u=θ 弧长, v=y） */
 var uc=uw/2,vc=y0+uh*(1-G.y_c),rx=uw*(G.theta_h/(2*Math.PI)),ry=uh*G.y_h;
 var gr=ctx.createRadialGradient(uc,vc,2,uc,vc,Math.max(rx,ry));
 gr.addColorStop(0,'rgba(120,117,109,.88)');gr.addColorStop(.75,'rgba(142,139,131,.72)');
 gr.addColorStop(1,'rgba(180,177,169,.10)');
 ctx.fillStyle=gr;ctx.beginPath();ctx.ellipse(uc,vc,rx,ry,0,0,Math.PI*2);ctx.fill();
 ctx.strokeStyle='rgba(168,72,48,.55)';ctx.setLineDash([5,4]);ctx.lineWidth=1;ctx.stroke();ctx.setLineDash([]);
 /* 铭文叠加层 */
 ctx.fillStyle='#2a3f73';ctx.textAlign='center';
 G.inscriptions.forEach(function(o){
  if(o.cup!==cup)return;
  var px=x0+uw*(.5+o.u/(2*Math.PI)),py=y0+uh*(1-o.v);
  ctx.font=Math.round(Math.max(11,uh*o.size))+'px "WenQuanYi Micro Hei",serif';
  if(o.vertical){for(var i=0;i<o.text.length;i++)ctx.fillText(o.text[i],px,py+(i-2.5)*uh*o.size*1.35);}
  else ctx.fillText(o.text,px,py);
 });
 ctx.textAlign='left';ctx.fillStyle=INK2;ctx.font='12px "WenQuanYi Micro Hei",serif';
 ctx.fillText('u = r_mean·θ（弧长 UV）　接缝 θ=π 在两端　→　首末列差 '+SR.first.toFixed(4)
   +' ／ 邻列中位差 '+SR.med.toFixed(4)+' ＝ 接缝比 '+SR.ratio.toFixed(3),x0,y0+uh+22);
 ctx.fillText('虚线椭圆＝手持弧形手感磨砂区（同一曲面面片分区，非镂空）｜蓝字＝铭文叠加层，不进网格 · C 切 L/R 杯',x0,y0+uh+42);
}
function drawRef(){
 if(!showRef)return;var im=(mode==='unfold'||mode==='wire')?IMGEL.line:IMGEL.photo;
 if(!im.complete||!im.naturalWidth)return;
 ctx.globalAlpha=.30;var s=Math.min((W-40)/im.naturalWidth,(H-160)/im.naturalHeight);
 ctx.drawImage(im,(W-im.naturalWidth*s)/2,70+(H-160-im.naturalHeight*s)/2,im.naturalWidth*s,im.naturalHeight*s);
 ctx.globalAlpha=1;
}
function draw(){
 ctx.clearRect(0,0,W,H);drawRef();
 if(mode==='solid')drawSolid();else if(mode==='wire')drawWire();else drawUnfold();
 ctx.fillStyle=INK;ctx.font='17px "WenQuanYi Micro Hei",serif';ctx.textAlign='left';
 ctx.fillText('真言（咒）品茗杯 · 手持弧形手感磨砂',14,44);ctx.textAlign='left';
 var hud=document.getElementById('hud');
 hud.innerHTML='自检 '+G.meta.selfcheck.pass_n+'/'+G.meta.selfcheck.check_n+' ｜ '+G.meta.V+' v / '+G.meta.F+' f / '+G.meta.E+' e'
  +'<br>非镂空硬判据：边界边 '+G.meta.BND+' · χ '+G.meta.chi+' · 亏格 '+G.meta.genus+' · 共曲面残差 '+G.meta.rad_res.toExponential(1)
  +'<br>磨砂区 '+G.meta.matte_n+' 面片 ｜ 宽/杯宽 '+G.meta.measure.ellipse.frac_w.toFixed(4)
  +' ｜ 高/杯高 '+G.meta.measure.ellipse.frac_h.toFixed(4)+' ｜ 接缝比 '+SR.ratio.toFixed(3);
 document.getElementById('foot').textContent='三档：展开／线稿／三维 ｜ 拖拽旋转 · 滚轮缩放 · P 衬底 · M 磨砂 · 1/2/3 切档'
  +' ｜ C 切 L/R 杯 · 零外链 · 断网可开 · 铭文只叠加 · 读数来自 AI 生成图/线描稿，非实物取样';
}
/* ---- 交互 ---- */
var drag=false,lx=0,ly=0;
cv.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;spin=false;});
cv.addEventListener('pointermove',function(e){if(!drag)return;yaw+=(e.clientX-lx)*.008;pitch=Math.max(-1.2,Math.min(1.2,pitch-(e.clientY-ly)*.006));lx=e.clientX;ly=e.clientY;draw();});
cv.addEventListener('pointerup',function(){drag=false;});cv.addEventListener('pointercancel',function(){drag=false;});
cv.addEventListener('wheel',function(e){e.preventDefault();zoom=Math.max(.6,Math.min(2.4,zoom*(e.deltaY>0?.93:1.07)));draw();},{passive:false});
function setMode(m){mode=m;document.querySelectorAll('[data-m]').forEach(function(b){b.classList.toggle('on',b.dataset.m===m);});draw();}
document.querySelectorAll('[data-m]').forEach(function(b){b.onclick=function(){setMode(b.dataset.m);};});
document.getElementById('bRef').onclick=function(){showRef=!showRef;this.classList.toggle('on',showRef);draw();};
document.getElementById('bM').onclick=function(){hiMatte=!hiMatte;this.classList.toggle('on',hiMatte);draw();};
document.getElementById('bPanel').onclick=function(){showPanel=!showPanel;document.getElementById('panel').style.display=showPanel?'block':'none';};
document.getElementById('panel').innerHTML='<h3>判据与口径</h3><table>'
 +'<tr><td>核心裁决</td><td>中间不是镂空，是手持弧形手感磨砂：同一回转曲面上的椭圆哑光触感面片分区</td></tr>'
 +'<tr><td>非镂空证据</td><td>边界边 '+G.meta.BND+' ｜ χ '+G.meta.chi+' ｜ 亏格 '+G.meta.genus+' ｜ 共曲面径向残差 '+G.meta.rad_res.toExponential(1)+'</td></tr>'
 +'<tr><td>成品图像素</td><td>磨砂区内色 ≠ 背景 '+G.meta.ev.dist_to_bg+'（未透出）；≠ 同杯釉面 '+G.meta.ev.dist_to_glaze+'（材质分面）；边界梯度 '+G.meta.ev.edge_gradient+'</td></tr>'
 +'<tr><td>实测</td><td>杯高 '+G.meta.measure.cup_h+' px · 宽高比 '+G.meta.measure.ratio+' · 逐行 50 点剖面只作线性插值</td></tr>'
 +'<tr><td>接缝闭合</td><td>首末列差 ÷ 邻列中位差 = '+SR.ratio.toFixed(3)+'（上游口径，1 附近即与普通相邻列无异）</td></tr>'
 +'<tr><td>铭文</td><td>只作叠加层，不进网格；「大明咒／無上咒」图28 未见，标 I 级存疑</td></tr>'
 +'<tr><td>边界</td><td>AI 生成图非实物取样，不宣称开模尺寸；被否稿（镂空假设）另库留痕</td></tr></table>';
addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='1')setMode('solid');else if(k==='2')setMode('wire');else if(k==='3')setMode('unfold');
 else if(k==='p')document.getElementById('bRef').click();else if(k==='m')document.getElementById('bM').click();
 else if(k==='?')document.getElementById('bPanel').click();else if(k==='c'){cup=cup==='R'?'L':'R';draw();}});
function loop(){if(spin&&mode==='solid'){yaw+=.003;draw();}requestAnimationFrame(loop);}
draw();loop();
</script></body></html>'''
html = (TPL.replace("__GEO__", json.dumps(D, ensure_ascii=False, separators=(",", ":")))
           .replace("__IMG__", json.dumps(IMG, ensure_ascii=False)))
open(OUT, "w", encoding="utf-8").write(html)
print("HTML", OUT, os.path.getsize(OUT), "bytes · 三档 · 零外链 · 磨砂面片", len(G["matte_faces"]))
