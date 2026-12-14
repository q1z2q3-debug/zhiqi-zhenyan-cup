# -*- coding: utf-8 -*-
"""压手杯新版 · 单文件 3D 页面（零外链、断网可开）。

四档：① 三维釉面（可自由旋转）② 线稿三视 ③ 完整拓扑四视图 ④ 线稿三维可旋转。
几何、边集、两张参考图全部内联；渲染为软光栅画家算法，线框证「形没漂」。
输出 assets/压手杯_新版.html
"""
import json, os, sys, base64, io
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
A = os.path.join(CASE, "assets")
REF = os.path.join(CASE, "reference")
G = json.load(open(os.path.join(A, "yashou_geom.json")))
TE = json.load(open(os.path.join(A, "yashou_topo_edges.json")))
TV = json.load(open(os.path.join(A, "yashou_topo_views.json")))

def b64(path, size):
    im = Image.open(path).convert("RGB"); im.thumbnail(size)
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
IMG = {"photo": b64(os.path.join(REF, "压手杯_青白釉成品.png"), (520, 700)),
       "wire": b64(os.path.join(REF, "压手杯_曲面网格线框.png"), (520, 700))}

# 页面只需这些字段，避免内联两份完整边集
G_PAGE = {k: G[k] for k in ("V","F","E","chi","genus","BND","ZERO","quad","seg","N","wall",
                            "verts","faces","topo","profile_50","p50_sha16","rim","measure",
                            "selfcheck","honest")}
GEO_JSON = json.dumps(G_PAGE, ensure_ascii=False, separators=(",", ":"))
TE_JSON = json.dumps(dict(edges=TE["edges"], E=TE["E"], levels=TE["levels"],
                          scale=TE["scale"], cell=TE["cell"], origin=TE["origin"], views=TE["views"]),
                     separators=(",", ":"))
IMG_JSON = json.dumps(IMG, ensure_ascii=False)
TV_JSON = json.dumps(dict(svg_bytes=TV["svg_bytes"], n_segments=TV["n_segments"],
                          n_edges=TV["n_edges"], W=TV["W"], H=TV["H"]), separators=(",", ":"))

HTML = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>压手杯 · 新版 · 拓扑线框与三维</title>
<style>
*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;background:#f8f5ec;
 font-family:"WenQuanYi Micro Hei","Noto Serif CJK SC",serif;color:#33322f}
#cv{display:block;width:100vw;height:100vh;touch-action:none}
#top{position:fixed;top:0;left:0;right:0;padding:8px 10px;display:flex;flex-wrap:wrap;gap:5px;
 background:rgba(248,245,236,.92);border-bottom:1px solid #d9d2c0;z-index:5}
button{font:inherit;font-size:12px;padding:5px 9px;border:1px solid #c9c2b2;background:#fbf9f2;
 color:#33322f;border-radius:3px;cursor:pointer;white-space:nowrap}
button.on{background:#3a607a;color:#fff;border-color:#3a607a}
#hud{position:fixed;left:10px;bottom:36px;font-size:11px;line-height:1.6;color:#5a5850;
 background:rgba(248,245,236,.82);padding:6px 9px;border-left:2px solid #a8482f;max-width:78vw;z-index:4}
#foot{position:fixed;bottom:0;left:0;right:0;font-size:11px;color:#78746b;padding:6px 10px;
 background:rgba(248,245,236,.92);border-top:1px solid #d9d2c0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;z-index:4}
@media(max-width:600px){#top{overflow-x:auto;flex-wrap:nowrap}button{font-size:11px;padding:5px 7px}}
</style></head><body>
<canvas id="cv"></canvas>
<div id="top">
 <button data-m="solid" class="on">① 三维釉面</button><button data-m="wire">② 线稿三视</button>
 <button data-m="topo4">③ 完整拓扑四视</button><button data-m="wire3d">④ 线稿三维可旋转</button>
 <button id="bP">P 参考衬底</button><button id="bFull">F 完整/抽稀</button>
 <button id="bSpin">R 自转</button><button id="bCull">Q 剔背面</button>
</div>
<div id="hud"></div><div id="foot"></div>
<script>
var G=__GEO__,TE=__TE__,TV=__TV__,IMG=__IMG__;
var IMGEL={};for(var k in IMG){var im=new Image();im.src=IMG[k];IMGEL[k]=im;}
var cv=document.getElementById('cv'),ctx=cv.getContext('2d');
var W=0,H=0,DPR=Math.min(devicePixelRatio||1,2);
function resize(){W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);}
addEventListener('resize',function(){resize();draw();});resize();
var mode='solid',yaw=0,pitch=.10,zoom=1,spin=false,showRef=false,wireFull=true,cull=false;
var INK='#33322f',INK2='#78746b',LINE='#d9d2c0',ACC='#a8482f';
var LEVEL_COL=['#2f3f4a','#4a6270','#6c8490','#96a8ae','#c4cdd0'];
function rot(p){var cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 var X=p[0]*cy+p[2]*sy,Z=-p[0]*sy+p[2]*cy;
 return [X,p[1]*cp-Z*sp,p[1]*sp+Z*cp];}
function proj(p){var s=Math.min(W,H)*.40*zoom;return [W/2+p[0]*s,H/2+24-p[1]*s*.95,p[2]];}
function normal(a,b,c){var n=[(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),
 (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),
 (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])];
 var L=Math.hypot(n[0],n[1],n[2])||1;return [n[0]/L,n[1]/L,n[2]/L];}

/* ① 三维釉面：软光栅画家算法，内壁作最底层只在口沿开口露出渐暗 */
function drawSolid(){
 var rp=G.verts.map(rot),P=rp.map(proj),fs=G.faces,arr=[];
 for(var i=0;i<fs.length;i++){var f=fs[i],n=normal(rp[f[0]],rp[f[1]],rp[f[2]]);
  if(n[2]<-0.02)continue;
  var isInner=i>=G.rim.inner_face_start,isRim=i>=G.rim.face_start&&!isInner;
  var lam=Math.max(0,n[0]*.42+n[1]*.66+n[2]*.55);
  arr.push([isInner?-1e6:(rp[f[0]][2]+rp[f[1]][2]+rp[f[2]][2])/3,i,lam]);}
 arr.sort(function(x,y){return x[0]-y[0];});
 for(var j=0;j<arr.length;j++){var i=arr[j][1],lam=arr[j][2],f=fs[i];
  var isInner=i>=G.rim.inner_face_start,isRim=i>=G.rim.face_start&&!isInner,rgb;
  if(isInner){var yy=(G.verts[f[0]][1]+G.verts[f[1]][1]+G.verts[f[2]][1])/3;
   var dep=Math.max(0,Math.min(1,(1.024-yy)/.40)),iv=.90-.26*dep+lam*.06;
   rgb=[224*iv,221*iv,214*iv];}
  else if(isRim){var rv=.94+lam*.10;rgb=[250*rv,248*rv,243*rv];}
  else{var v=.82+lam*.18;rgb=[246*v,243*v,237*v];}
  ctx.fillStyle='rgb('+Math.min(255,Math.round(rgb[0]))+','+Math.min(255,Math.round(rgb[1]))+','+Math.min(255,Math.round(rgb[2]))+')';
  ctx.beginPath();ctx.moveTo(P[f[0]][0],P[f[0]][1]);
  for(var q=1;q<f.length;q++)ctx.lineTo(P[f[q]][0],P[f[q]][1]);
  ctx.closePath();ctx.fill();
  /* 同色极细描边消软光栅面缝（不改几何、不改着色） */
  ctx.strokeStyle=ctx.fillStyle;ctx.lineWidth=.6;ctx.stroke();}
 ctx.textAlign='left';
}

/* ② 线稿三视：同一网格正交派生 */
function drawWire(){
 var VIEWS=[{t:'① 正视',p:function(q){return[q[0],q[1]];}},
            {t:'② 侧视',p:function(q){return[q[2],q[1]];}},
            {t:'③ 俯视',p:function(q){return[q[0],-q[2]];}}];
 var cw=(W-40)/3,ch=H-140;
 for(var i=0;i<3;i++){var v=VIEWS[i],ox=10+i*cw,oy=72;
  ctx.fillStyle='#fbf9f2';ctx.fillRect(ox,oy,cw-10,ch);ctx.strokeStyle=LINE;ctx.strokeRect(ox,oy,cw-10,ch);
  var pts=G.verts.map(v.p),xa=Math.min.apply(null,pts.map(q=>q[0])),xb=Math.max.apply(null,pts.map(q=>q[0])),
      ya=Math.min.apply(null,pts.map(q=>q[1])),yb=Math.max.apply(null,pts.map(q=>q[1]));
  var sc=Math.min((cw-40)/(xb-xa),(ch-40)/(yb-ya)),cx=(xa+xb)/2,cy=(ya+yb)/2;
  var P=pts.map(q=>[ox+(cw-10)/2+(q[0]-cx)*sc,oy+ch/2-(q[1]-cy)*sc]);
  ctx.strokeStyle='#6c8490';ctx.lineWidth=.8;ctx.beginPath();
  for(var j=0;j<G.topo.length;j++){var a=G.topo[j][0],b=G.topo[j][1];
   ctx.moveTo(P[a][0],P[a][1]);ctx.lineTo(P[b][0],P[b][1]);}ctx.stroke();
  ctx.fillStyle=INK;ctx.textAlign='center';ctx.font='15px "WenQuanYi Micro Hei",serif';
  ctx.fillText(v.t,ox+(cw-10)/2,oy+22);ctx.textAlign='left';}
}

/* ③ 完整拓扑四视图：与独立 SVG 同一份边集/投影/色阶 */
var YAWT=35*Math.PI/180,PIT=22*Math.PI/180;
function rotT(q){var x=q[0],y=q[1],z=q[2],cy=Math.cos(YAWT),sy=Math.sin(YAWT),cp=Math.cos(PIT),sp=Math.sin(PIT);
 var X=x*cy+z*sy,Z=-x*sy+z*cy;return [X,y*cp-Z*sp,y*sp+Z*cp];}
var TV4=[{t:'① 正视 FRONT',p:q=>[q[0],q[1]],d:q=>q[2]},
         {t:'② 侧视 SIDE', p:q=>[q[2],q[1]],d:q=>q[0]},
         {t:'③ 俯视 TOP',  p:q=>[q[0],-q[2]],d:q=>q[1]},
         {t:'④ 轴测立体 ISO',p:q=>[rotT(q)[0],rotT(q)[1]],d:q=>rotT(q)[2]}];
var CACHE=null;
function cache4(){if(CACHE)return CACHE;CACHE=[];
 for(var i=0;i<4;i++){var v=TV4[i],P=[],D=[];
  for(var j=0;j<G.V;j++){P.push(v.p(G.verts[j]));D.push(v.d(G.verts[j]));}
  CACHE.push({P:P,D:D,cx:(Math.min.apply(null,P.map(q=>q[0]))+Math.max.apply(null,P.map(q=>q[0])))/2,
   cy:(Math.min.apply(null,P.map(q=>q[1]))+Math.max.apply(null,P.map(q=>q[1])))/2,
   da:Math.min.apply(null,D),db:Math.max.apply(null,D)});}return CACHE;}
var CELLW=760,CELLH=740,ORIG=[[40,96],[800,96],[40,836],[800,836]],SCL=250,tZ=1,tX=0,tY=0;
function xy4(c,i,q){var o=ORIG[i],p=c.P[q];return [o[0]+CELLW/2+(p[0]-c.cx)*SCL,o[1]+CELLH/2-(p[1]-c.cy)*SCL];}
function drawTopo4(){
 var sc=Math.min(W/1600,(H-64)/1646)*tZ;
 ctx.save();ctx.setTransform(DPR*sc,0,0,DPR*sc,DPR*((W-1600*sc)/2+tX),DPR*(52+tY));
 ctx.fillStyle='#f8f5ec';ctx.fillRect(0,0,1600,1646);
 ctx.textAlign='center';ctx.fillStyle=INK;ctx.font='30px "WenQuanYi Micro Hei",serif';
 ctx.fillText('压手杯新版 · 整器矢量完整拓扑线框三维立体四视图',800,42);
 ctx.fillStyle=INK2;ctx.font='15px "WenQuanYi Micro Hei",serif';
 ctx.fillText('同一份封闭曲面正交派生 ｜ 长对正 · 高平齐 · 宽相等 ｜ 全部 '+G.E+' 条唯一面边，不抽稀',800,70);
 var C=cache4(),E=TE.edges;
 for(var i=0;i<4;i++){var o=ORIG[i],c=C[i];
  ctx.fillStyle='#fbf9f2';ctx.fillRect(o[0],o[1],CELLW,CELLH);
  ctx.strokeStyle=LINE;ctx.strokeRect(o[0],o[1],CELLW,CELLH);
  ctx.fillStyle=INK;ctx.font='17px "WenQuanYi Micro Hei",serif';ctx.fillText(TV4[i].t,o[0]+CELLW/2,o[1]+26);
  ctx.strokeStyle='#c9b9a4';ctx.setLineDash([7,5,2,5]);ctx.beginPath();
  ctx.moveTo(o[0]+CELLW/2,o[1]+40);ctx.lineTo(o[0]+CELLW/2,o[1]+CELLH-30);
  ctx.moveTo(o[0]+30,o[1]+CELLH/2);ctx.lineTo(o[0]+CELLW-30,o[1]+CELLH/2);ctx.stroke();ctx.setLineDash([]);
  var bk=[[],[],[],[],[]];
  for(var j=0;j<E.length;j++){var a=E[j][0],b=E[j][1],d=(c.D[a]+c.D[b])/2,
   li=Math.min(4,Math.floor((d-c.da)/(c.db-c.da+1e-12)*5));bk[li].push([a,b]);}
  for(var l=0;l<5;l++){ctx.strokeStyle=LEVEL_COL[l];ctx.lineWidth=.34*(1+.12*l);ctx.beginPath();
   for(var q=0;q<bk[l].length;q++){var a=bk[l][q][0],b=bk[l][q][1],
    p1=xy4(c,i,a),p2=xy4(c,i,b);ctx.moveTo(p1[0],p1[1]);ctx.lineTo(p2[0],p2[1]);}ctx.stroke();}}
 var y0=96+740*2+16;ctx.textAlign='left';ctx.fillStyle=INK2;ctx.font='13px "WenQuanYi Micro Hei",serif';
 ctx.fillText('深度色阶（近→远）：',40,y0+12);
 for(var l=0;l<5;l++){ctx.fillStyle=LEVEL_COL[l];ctx.fillRect(210+l*66,y0+4,44,4);}
 ctx.fillStyle=INK2;ctx.textAlign='right';
 ctx.fillText('完整边 '+G.E+' ｜ '+G.V+' v / '+G.F+' f / '+G.E+' e ｜ χ '+G.chi+' · g '+G.genus+' · 边界 '+G.BND,1560,y0+12);
 ctx.textAlign='left';ctx.fillText('宽高比 '+G.measure.ratio_wh+' ｜ 口/腹 '+G.measure.ratio_mouth_belly+' ｜ 颈/腹 '+G.measure.ratio_neck_belly+' ｜ 足/腹 '+G.measure.ratio_foot_belly,40,y0+38);
 ctx.restore();ctx.textAlign='left';
}

/* ④ 线稿三维：同一份完整/抽稀边集实时旋转投影 */
function drawWire3D(){
 var E=wireFull?TE.edges:G.topo,rp=G.verts.map(rot),P=rp.map(proj),
  da=Math.min.apply(null,rp.map(q=>q[2])),db=Math.max.apply(null,rp.map(q=>q[2]));
 var bk=[[],[],[],[],[]],EA=null,faceN=null,drawn=0;
 if(cull){EA={};for(var fi=0;fi<G.F;fi++){var f=G.faces[fi];
  for(var q=0;q<f.length;q++){var a=f[q],b=f[(q+1)%f.length],k=Math.min(a,b)*20000+Math.max(a,b);
   (EA[k]||(EA[k]=[])).push(fi);}}
  faceN=[];for(var fi=0;fi<G.F;fi++){var f=G.faces[fi],n=normal(rp[f[0]],rp[f[1]],rp[f[2]]);faceN.push(n[2]);}}
 for(var j=0;j<E.length;j++){var a=E[j][0],b=E[j][1];
  if(cull){var k=Math.min(a,b)*20000+Math.max(a,b),fs=EA[k],front=false;
   if(fs)for(var q=0;q<fs.length;q++)if(faceN[fs[q]]>0.02){front=true;break;}
   if(!front)continue;}
  var d=(rp[a][2]+rp[b][2])/2,li=Math.min(4,Math.floor((d-da)/(db-da+1e-12)*5));
  bk[li].push([a,b]);drawn++;}
 for(var l=0;l<5;l++){ctx.strokeStyle=LEVEL_COL[l];ctx.lineWidth=.40*(1+.10*l);ctx.beginPath();
  for(var q=0;q<bk[l].length;q++){var a=bk[l][q][0],b=bk[l][q][1];
   ctx.moveTo(P[a][0],P[a][1]);ctx.lineTo(P[b][0],P[b][1]);}ctx.stroke();}
 ctx.fillStyle=INK;ctx.textAlign='left';ctx.font='14px "WenQuanYi Micro Hei",serif';
 ctx.fillText('线稿三维 · 拖拽自由旋转 ／ 滚轮缩放 ／ F 完整·抽稀 ／ R 自转 ／ Q 剔背面',16,H-64);
 ctx.fillStyle=INK2;ctx.font='12px "WenQuanYi Micro Hei",serif';
 ctx.fillText('yaw '+(yaw*180/Math.PI).toFixed(1)+'° ｜ pitch '+(pitch*180/Math.PI).toFixed(1)
  +'° ｜ '+(wireFull?'完整 '+G.E+' 边':'抽稀 '+G.topo.length+' 边')+' ｜ '+(cull?'剔背面 画 '+drawn:'全画 '+E.length)
  +' ｜ 深度五档 ｜ rot(yaw,pitch)',16,H-44);ctx.textAlign='left';
}
function drawRef(){
 if(!showRef)return;
 var im=IMGEL[mode==='wire3d'?'wire':'photo'];if(!im||!im.complete||!im.naturalWidth)return;
 var s=Math.min(W*.30,H*.60),dw=im.naturalWidth,dh=im.naturalHeight,
  sc=Math.min(s/dw,s/dh);ctx.globalAlpha=.22;
 ctx.drawImage(im,W-dw*sc-16,H-dh*sc-40,dw*sc,dh*sc);ctx.globalAlpha=1;
}
function draw(){
 ctx.clearRect(0,0,W,H);drawRef();
 if(mode==='solid')drawSolid();else if(mode==='wire')drawWire();
 else if(mode==='topo4')drawTopo4();else drawWire3D();
 document.getElementById('hud').style.display=(mode==='topo4'||mode==='wire3d')?'none':'block';
 document.getElementById('hud').innerHTML='自检 '+G.selfcheck.pass_n+'/'+G.selfcheck.check_n
  +' ｜ '+G.V+' v / '+G.F+' f / '+G.E+' e<br>非镂空硬判据：边界 '+G.BND+' · χ '+G.chi+' · 亏格 '+G.genus+' · 零面积 '+G.ZERO
  +'<br>宽高比 '+G.measure.ratio_wh+' ｜ 口/腹 '+G.measure.ratio_mouth_belly+' ｜ 颈/腹 '+G.measure.ratio_neck_belly
  +'<br>足/腹 '+G.measure.ratio_foot_belly+' ｜ 唇弧 12 环 G¹ ｜ 50 点剖面 '+G.p50_sha16;
 document.getElementById('foot').textContent='压手杯新版 · 四档（三维／线稿三视／拓扑四视／线稿三维可旋转）｜ 拖拽自由旋转 · 滚轮缩放 · 1–4 切档 · 0 复位 · F 完整/抽稀 · R 自转 · Q 剔背面 · P 衬底 ｜ 零外链 · 断网可开 · 矢量主交付：压手杯_完整拓扑线框四视图.svg ｜ 读数非实物取样';
}
var drag=false,lx=0,ly=0;
cv.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;spin=false;});
cv.addEventListener('pointerup',function(){drag=false;});
cv.addEventListener('pointermove',function(e){if(!drag)return;
 if(mode==='topo4'){tX+=e.clientX-lx;tY+=e.clientY-ly;}
 else{yaw+=(e.clientX-lx)*.008;pitch=Math.max(-1.2,Math.min(1.2,pitch-(e.clientY-ly)*.006));}
 lx=e.clientX;ly=e.clientY;draw();});
cv.addEventListener('wheel',function(e){e.preventDefault();
 if(mode==='topo4')tZ=Math.max(.7,Math.min(6,tZ*(e.deltaY>0?.90:1.11)));
 else zoom=Math.max(.6,Math.min(2.4,zoom*(e.deltaY>0?.93:1.07)));
 draw();},{passive:false});
function setMode(m){mode=m;document.querySelectorAll('[data-m]').forEach(function(b){b.classList.toggle('on',b.dataset.m===m);});draw();}
document.querySelectorAll('[data-m]').forEach(function(b){b.onclick=function(){setMode(b.dataset.m);};});
document.getElementById('bP').onclick=function(){showRef=!showRef;this.classList.toggle('on',showRef);draw();};
document.getElementById('bFull').onclick=function(){wireFull=!wireFull;this.classList.toggle('on',wireFull);draw();};
document.getElementById('bSpin').onclick=function(){spin=!spin;this.classList.toggle('on',spin);};
document.getElementById('bCull').onclick=function(){cull=!cull;this.classList.toggle('on',cull);draw();};
addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='1')setMode('solid');else if(k==='2')setMode('wire');else if(k==='3')setMode('topo4');else if(k==='4')setMode('wire3d');
 else if(k==='p')document.getElementById('bP').click();else if(k==='f')document.getElementById('bFull').click();
 else if(k==='r')document.getElementById('bSpin').click();else if(k==='q')document.getElementById('bCull').click();
 else if(k==='0'){yaw=0;pitch=.10;zoom=1;tZ=1;tX=tY=0;draw();}});
function loop(){if(spin&&(mode==='solid'||mode==='wire3d')){yaw+=.003;draw();}requestAnimationFrame(loop);}
draw();loop();
</script></body></html>'''

HTML = (HTML.replace("__GEO__", GEO_JSON).replace("__TE__", TE_JSON)
        .replace("__TV__", TV_JSON).replace("__IMG__", IMG_JSON))
OUT = os.path.join(A, "压手杯_新版.html")
open(OUT, "w", encoding="utf-8").write(HTML)
print("YASHOU_HTML", OUT, os.path.getsize(OUT), "bytes · 四档 · 零外链 · 内联两张参考")
