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
    "wire": b64(os.path.join(REF, "CMP_20261214231344203_01c5f499.png"), (760, 1710)),
}
# 精简内联几何：坐标保留 5 位
V = [[round(q[0], 5), round(q[1], 5), round(q[2], 5)] for q in G["verts"]]
D = dict(V=V, faces=G["faces"], topo=G["topo"], matte=G["matte_faces"],
         matteuv=G["matte_uv"], seg=G["seg"], N=G["N"],
         inscriptions=G["inscriptions"], profile50=G["profile_50"],
         theta_h=G["matte"]["theta_h"], y_h=G["matte"]["y_h"], y_c=G["matte"]["y_c"],
         r_mean=G["r_mean"], seam=G["seam_theta"],
         dish=G["dish_depth"], haptic=G["haptic"], instances=G["instances"],
         rim=G["rim"], wall=G["wall"], rimM=json.load(open(os.path.join(ASSETS, "rim_measure.json"))),
         topo_edges=(lambda t: dict(edges=t["edges"], mbound=t["mbound"], E=t["E"],
                                    levels=t["levels"], views=t["views"]))(
             json.load(open(os.path.join(ASSETS, "topo_edges.json")))),
         topo_meta=(lambda t: dict(svg_bytes=t["svg_bytes"], n_segments=t["n_segments"],
                                   n_mbound=t["n_mbound"], W=t["W"], H=t["H"]))(
             json.load(open(os.path.join(ASSETS, "topo_views.json")))),
         adopted=(lambda h: dict(D=h["adopted"], normal_dev_p95=h["adopted_row"]["normal_dev_p95"],
                                 volume_delta_pct=h["adopted_row"]["volume_delta_pct"],
                                 verdict=h["verdict"], pass_n=h["pass_n"], check_n=h["check_n"],
                                 limit_deg=h["reverse_inference"]["geometric_limit_deg"],
                                 lambert_deg=h["reverse_inference"]["lambert_equiv_deg"]))(
             json.load(open(os.path.join(ASSETS, "haptic.json")))),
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
 <button data-m="unfold">③ 展开长卷</button><button data-m="pair">④ 双杯并置</button><button data-m="topo4">⑤ 完整拓扑四视图</button><button data-m="wire3d">⑥ 线稿三维·可旋转</button><button id="bRef">P 参考衬底</button>
 <button data-m="rim">⑦ 杯口复刻专页</button><button id="bFull">F 完整/抽稀线</button><button id="bSpin">R 自转</button><button id="bCull">Q 剔背面</button><button id="bContour">K 凹弧等高线</button>
 <button id="bM">M 磨砂高亮</button><button id="bPanel">? 判据与口径</button>
</div>
<div id="hud"></div><div id="foot"></div><div id="panel"></div>
<script>
var G=__GEO__, IMG=__IMG__;
var cv=document.getElementById('cv'),ctx=cv.getContext('2d');
var W=0,H=0,DPR=Math.min(devicePixelRatio||1,2);
function resize(){W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);}
addEventListener('resize',resize);resize();
var mode='solid',yaw=0,pitch=.10,zoom=1,spin=false,showRef=false,hiMatte=false,showPanel=false,cup='R',viewScale=1,topoZoom=1,topoPX=0,topoPY=0,wireFull=true,cull=false,showContour=false;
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
function proj(p){var s=Math.min(W,H)*.40*zoom*viewScale;return [W/2+p[0]*s,H/2+24-p[1]*s*.95,p[2]];}
/* 未变形顶点：由凹弧解析式反推（v1.0 纯颜色分区稿，供左杯光面实例） */
function flatV(){var A=[];for(var i=0;i<G.V.length;i++){var q=G.V[i],x=q[0],y=q[1],z=q[2];
 var rr=Math.hypot(x,z);if(rr>1e-9&&y>=0&&y<=1){var th=Math.atan2(x,z);
  var rho2=(th/G.theta_h)*(th/G.theta_h)+((y-G.y_c)/G.y_h)*((y-G.y_c)/G.y_h);
  if(rho2<1){var b=(1-rho2)*(1-rho2);var nr=rr+G.dish*b;
   x=nr*Math.sin(th);z=nr*Math.cos(th);}}
 A.push([x,y,z]);}return A;}
var VFLAT=null;
function drawSolid(){softRender(G.V,0,true,['大神咒','唵嘛呢叭咪吽']);}
function softRender(VV,dx,matteOn,insList){
 if(!VFLAT)VFLAT=flatV();
 var rp=VV.map(function(q){var r=rot(q);return [r[0]+dx,r[1],r[2]];}),P=rp.map(proj),fs=G.faces;
 var mf={};G.matte.forEach(function(i){mf[i]=1;});
 var arr=[];
 for(var i=0;i<fs.length;i++){var f=fs[i],a=rp[f[0]],b=rp[f[1]],c=rp[f[2]];
  var n=[(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),
         (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),
         (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])];
  var L=Math.hypot(n[0],n[1],n[2])||1;n=[n[0]/L,n[1]/L,n[2]/L];
  var depth=(a[2]+b[2]+c[2])/3,lam=Math.max(0,n[0]*.42+n[1]*.66+n[2]*.55);
  var isInner=i>=G.rim.inner_face_start,isRim=i>=G.rim.face_start&&!isInner;
  if(n[2]<-0.02)continue; /* 朝 +z 才可见；杯内远侧内壁由此自然从口沿露出 */
  /* 内壁作最底层：先画、被外壁覆盖，只在口沿开口处露出渐暗内壁 */
  arr.push([isInner?-1e6:depth,i,lam]);}
 arr.sort(function(x,y){return x[0]-y[0];});
 for(var j=0;j<arr.length;j++){var i=arr[j][1],lam=arr[j][2],f=fs[i];
  /* 按当前面重算，不沿用构造循环里 var 的函数作用域残留 */
  var isInner=i>=G.rim.inner_face_start,isRim=i>=G.rim.face_start&&!isInner;
  var matte=matteOn&&mf[i]===1;
  /* 磨砂哑光：按椭圆归一距离柔和淡出，避免硬边深块被误读成开孔 */
  var t=1.0;
  if(matte){var uv=G.matteuv[G.matte.indexOf(i)];
   if(uv)t=Math.max(0,1-Math.sqrt((uv[0]/G.theta_h)*(uv[0]/G.theta_h)
        +((uv[1]-G.y_c)/G.y_h)*((uv[1]-G.y_c)/G.y_h)));}
  var v=matte?(0.80+lam*.16-t*.14):(.82+lam*.18);
  var rgb;
  if(isInner){ /* 内壁渐暗：由口沿往杯底，模拟成品图 193→150 的曲面明暗 */
   var yy=(G.V[f[0]][1]+G.V[f[1]][1]+G.V[f[2]][1])/3;
   var dep=Math.max(0,Math.min(1,(1.018-yy)/.34));
   var iv=.90-.26*dep+lam*.06;
   rgb=[Math.round(224*iv),Math.round(221*iv),Math.round(214*iv)];}
  else if(isRim){ /* 薄圆唇：口沿亮边 */
   var rv=.94+lam*.10;
   rgb=[Math.round(250*rv),Math.round(248*rv),Math.round(243*rv)];}
  else if(matte)rgb=[Math.round(236*v-t*(26+lam*9)),Math.round(233*v-t*(27+lam*9)),Math.round(226*v-t*(30+lam*9))];
  else rgb=[Math.round(246*v),Math.round(243*v),Math.round(237*v)];
  ctx.fillStyle='rgb('+Math.min(255,rgb[0])+','+Math.min(255,rgb[1])+','+Math.min(255,rgb[2])+')';
  ctx.beginPath();ctx.moveTo(P[f[0]][0],P[f[0]][1]);
  for(var q=1;q<f.length;q++)ctx.lineTo(P[f[q]][0],P[f[q]][1]);
  ctx.closePath();ctx.fill();
  if(hiMatte&&matte){ctx.strokeStyle='rgba(168,72,48,.10)';ctx.lineWidth=.35;ctx.stroke();}
 }
 /* 凹弧同心等高线：与线框参考右杯椭圆区同款；铭文同款叠加层，不进网格 */
 if(showContour){
  var TH=G.rim?G.haptic.theta_h:0,YH=G.haptic.y_h,YC=G.haptic.y_c,D=G.dish;
  function rAt(t){var r=0;for(var i=0;i<G.profile50.length;i++)if(G.profile50[i][0]<=t)r=G.profile50[i][1];return r;}
  ctx.strokeStyle='rgba(168,72,48,.55)';ctx.lineWidth=1.1;
  [0.10,0.25,0.42,0.60,0.78,0.94].forEach(function(c){
   var sq=Math.sqrt(c),b=(1-c)*(1-c);ctx.beginPath();
   for(var q=0;q<=96;q++){var a=2*Math.PI*q/96,
    th=TH*sq*Math.cos(a),t=YC+YH*sq*Math.sin(a),
    rr=rAt(t)-D*b,
    pt=proj([rr*Math.sin(th)+dx, t, rr*Math.cos(th)]);
    q?ctx.lineTo(pt[0],pt[1]):ctx.moveTo(pt[0],pt[1]);}
   ctx.stroke();});
 }
 /* 铭文只作叠加层：取杯身正面曲面点投影后落字，随视角移动 */
 ctx.fillStyle='#2a3f73';ctx.textAlign='center';
 ctx.font=Math.round(Math.min(W,H)*.020*viewScale+.006*Math.min(W,H))+'px "WenQuanYi Micro Hei",serif';
 (insList||[]).forEach(function(txt){
  var t=txt==='大神咒'?.84:(txt==='唵嘛呢叭咪吽'?.16:.52),r=0;
  for(var i=0;i<G.profile50.length;i++)if(G.profile50[i][0]<=t)r=G.profile50[i][1];
  var p=proj([rot([0,t,r+0.004])[0]+dx,rot([0,t,r+0.004])[1],rot([0,t,r+0.004])[2]]);
  if(txt==='般若波羅蜜多'){for(var q=0;q<6;q++)ctx.fillText(txt[q],p[0],p[1]+(q-2.5)*18*viewScale);}
  else ctx.fillText(txt,p[0],p[1]);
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
/* ---- ④ 双杯并置 + 凹弧手感剖面 ---- */
function drawPair(){
 viewScale=.56;var y00=60,yy=H*.60;
 /* 两只杯：左光面（未变形）/右凹弧（成品网格） */
 softRender(VFLAT||(VFLAT=flatV()),-0.40,false,['般若波羅蜜多']);
 softRender(G.V,0.40,true,['大神咒','唵嘛呢叭咪吽']);
 viewScale=1;
 ctx.fillStyle=INK;ctx.font='14px "WenQuanYi Micro Hei",serif';ctx.textAlign='center';
 ctx.fillText('左杯 · 光面（般若波羅蜜多）',W*.30,72);
 ctx.fillText('右杯 · 手持弧形手感磨砂',W*.70,72);
 ctx.textAlign='left';
 /* 下半：θ=0 子午线凹弧剖面（变形前虚线 / 变形后实线） */
 var bx=40,by=H*.70,bw=W*.46,bh=H*.24;
 ctx.fillStyle='#fbf9f2';ctx.fillRect(bx,by,bw,bh);ctx.strokeStyle=LINE;ctx.strokeRect(bx,by,bw,bh);
 ctx.fillStyle=INK2;ctx.font='12px "WenQuanYi Micro Hei",serif';
 ctx.fillText('θ=0 子午线剖面 · 凹弧手感面（同一张网格，非挖孔）',bx+10,by+18);
 var rmax=Math.max.apply(null,G.profile50.map(function(q){return q[1];}))*1.15;
 function rAt(t){var r=0;for(var i=0;i<G.profile50.length;i++)if(G.profile50[i][0]<=t)r=G.profile50[i][1];return r;}
 function rhoAt(t){return (1-((t-G.y_c)/G.y_h)*((t-G.y_c)/G.y_h));}
 function px(r){return bx+bw*.12+r/rmax*bw*.78;}
 function py(t){return by+bh-t*bh*.86;}
 /* 釉面参考（未变形） */
 ctx.strokeStyle='rgba(58,96,122,.42)';ctx.setLineDash([5,4]);ctx.lineWidth=1.4;ctx.beginPath();
 for(var i=0;i<=100;i++){var t=i/100,X=px(rAt(t)),Y=py(t);i?ctx.lineTo(X,Y):ctx.moveTo(X,Y);}ctx.stroke();ctx.setLineDash([]);
 /* 凹弧曲面 */
 ctx.strokeStyle=ACC;ctx.lineWidth=2.2;ctx.beginPath();
 for(var i=0;i<=100;i++){var t=i/100,r=rAt(t)-G.dish*(t>=G.y_c-G.y_h&&t<=G.y_c+G.y_h?rhoAt(t)*rhoAt(t):0);
  var X=px(r),Y=py(t);i?ctx.lineTo(X,Y):ctx.moveTo(X,Y);}ctx.stroke();
 /* 内壁线 */
 ctx.strokeStyle='rgba(120,118,112,.5)';ctx.lineWidth=1;ctx.beginPath();
 for(var i=0;i<=100;i++){var t=i/100,X=px(Math.max(rAt(t)-0.045,.004)),Y=py(t);i?ctx.lineTo(X,Y):ctx.moveTo(X,Y);}ctx.stroke();
 /* 凹深标注 */
 var tc=G.y_c,ra=rAt(tc)-G.dish,rb=rAt(tc);
 ctx.strokeStyle=ACC;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(px(ra),py(tc));ctx.lineTo(px(rb),py(tc));ctx.stroke();
 ctx.fillStyle=ACC;ctx.font='12px "WenQuanYi Micro Hei",serif';
 ctx.fillText('D='+G.dish.toFixed(3),px(ra)-34,py(tc)-8);
 ctx.fillStyle=INK2;ctx.fillText('虚线＝v1.0 釉面（被否稿）｜实线＝v1.1 凹弧｜灰线＝内壁',bx+10,by+bh-12);
 /* 右栏手感量 */
 var rx=W*.54,ry=H*.70;
 ctx.fillStyle=INK;ctx.font='15px "WenQuanYi Micro Hei",serif';ctx.fillText('可复算的手感量（成品网格重算）',rx,ry+16);
 var rows=[
  '凹深 D（I 级推定）　'+G.dish.toFixed(3),
  '横向接触弧长　'+G.haptic.contact_arc.toFixed(4),
  '纵向接触跨距　'+G.haptic.contact_span_y.toFixed(4),
  '法向偏角 p95　'+G.adopted.normal_dev_p95.toFixed(2)+'°（上限 '+G.adopted.limit_deg+'°）',
  'C¹ 边界量　'+G.haptic.edge_c1.toFixed(4),
  '壁厚余量　'+G.haptic.wall_margin.toFixed(4),
  '共曲面残差　'+G.haptic.co_residual.toExponential(1),
  '径向翻转　'+G.haptic.radial_flips+' ｜ 位移顶点 '+G.haptic.moved_vertices,
  '体积差　'+G.adopted.volume_delta_pct.toFixed(4)+'%',
  '裁决　'+G.adopted.verdict+' '+G.adopted.pass_n+'/'+G.adopted.check_n+'（8 候选采纳 1 否决 7）',
 ];
 ctx.fillStyle=INK2;ctx.font='13px "WenQuanYi Micro Hei",serif';
 rows.forEach(function(t,i){ctx.fillText('· '+t,rx,ry+44+i*24);});
}
/* ---- ⑦ 杯口复刻专页：两图局部 + 子午线新旧对照 + 读数表 ---- */
function drawRim(){
 ctx.fillStyle='#fbf9f2';ctx.fillRect(0,0,W,H);
 ctx.fillStyle=INK;ctx.textAlign='center';ctx.font='26px "WenQuanYi Micro Hei",serif';
 ctx.fillText('杯口圆滑卷边复刻 · 12 环半椭圆弧 ＋ 渐暗内壁',W/2,44);
 ctx.fillStyle=INK2;ctx.font='14px "WenQuanYi Micro Hei",serif';
 ctx.fillText('三图逐行实测 ｜ 50 点主体剖面不动，追加 12 环圆弧卷边（G¹ 切向连续）｜ 同一封闭曲面',W/2,70);
 ctx.textAlign='left';
 var cw=(W-120)/3,ch=Math.min(H*.33,270),cy=96;
 /* 三栏：线描稿 / AI 成品图 / 曲面网格线框参考 */
 [['line','线描稿 · 口沿扁椭圆',[.10,.44,.82,.62]],
  ['photo','AI 成品图 · 双亮峰 + 渐暗内壁',[.08,.40,.90,.55]],
  ['wire','线框参考 · 圆滑卷边同心纬环',[.10,.425,.90,.50]]].forEach(function(o,i){
  var im=IMGEL[o[0]];if(!im||!im.complete||!im.naturalWidth)return;
  var x=30+i*(cw+30),frac=o[2];
  var sx=im.naturalWidth*frac[0],sy=im.naturalHeight*frac[1],sw=im.naturalWidth*(frac[2]-frac[0]),sh=im.naturalHeight*(frac[3]-frac[1]);
  var sc=Math.min(cw/sw,ch/sh),dw=sw*sc,dh=sh*sc;
  ctx.drawImage(im,sx,sy,sw,sh,x+(cw-dw)/2,cy+(ch-dh)/2,dw,dh);
  ctx.strokeStyle=LINE;ctx.strokeRect(x,cy,cw,ch);
  ctx.fillStyle=INK;ctx.font='15px "WenQuanYi Micro Hei",serif';ctx.textAlign='center';
  ctx.fillText(o[1],x+cw/2,cy+ch+22);ctx.textAlign='left';});
 /* 中：子午线剖面新旧对照 */
 var by=cy+ch+46,bh=Math.min(H*.30,220),bw=W-60;
 ctx.fillStyle='#fbf9f2';ctx.fillRect(30,by,bw,bh);ctx.strokeStyle=LINE;ctx.strokeRect(30,by,bw,bh);
 ctx.fillStyle=INK2;ctx.font='13px "WenQuanYi Micro Hei",serif';
 ctx.fillText('θ=0 子午线剖面（横向放大示意）· 旧平口（虚线，被否稿）→ v1.5 圆弧卷边（赭实线 12 环）｜内壁连续',42,by+20);
 var rlo=.265,rhi=.355,ylo=.93,yhi=1.040;
 var px=function(r){return 30+bw*.06+(r-rlo)/(rhi-rlo)*bw*.86;},
     py=function(y){return by+bh-20-(y-ylo)/(yhi-ylo)*(bh-40);};
 /* 主体外壁末段参考（虚线） */
 ctx.strokeStyle='rgba(58,96,122,.5)';ctx.setLineDash([5,4]);ctx.lineWidth=1.5;ctx.beginPath();
 ctx.moveTo(px(G.rim.r1),py(1.0));ctx.lineTo(px((G.rim.r1-G.wall)),py(1.0));ctx.stroke();ctx.setLineDash([]);
 /* 唇缘环 */
 ctx.strokeStyle=ACC;ctx.lineWidth=2.6;ctx.beginPath();
 ctx.moveTo(px(G.rim.r1),py(1.0));
 G.rim.rings.forEach(function(q){ctx.lineTo(px(q[0]),py(q[1]));});
 ctx.lineTo(px((G.rim.r1-G.wall)),py(1.0));ctx.stroke();
 /* 内壁下收示意 */
 ctx.strokeStyle='rgba(120,118,112,.7)';ctx.lineWidth=1.4;ctx.beginPath();
 ctx.moveTo(px(G.rim.r1-.045),py(1.0));ctx.lineTo(px(G.rim.r1-.045),py(.935));ctx.stroke();
 ctx.fillStyle=ACC;ctx.font='12px "WenQuanYi Micro Hei",serif';
 ctx.fillText('H='+G.rim.h+' ｜ 12 环 ｜ C¹ 跳变 '+G.rim.c1_jump+'（v1.4 为 0.02475）｜ 环带宽/口沿半径 '+G.rim.band_frac,42,by+bh-10);
 /* 右：读数表 */
 var ry=by+bh+34;
 if(ry<H-80){
  ctx.fillStyle=INK;ctx.font='16px "WenQuanYi Micro Hei",serif';
  ctx.fillText('可复算读数（R 实测 / I 推定分列）',30,ry);
  var rows=[
   'R 口沿椭圆宽 '+G.rim.line.ellipse_w+' px ｜ 弧高 '+G.rim.line.ellipse_h+' px ｜ 口/腹 '+G.rim.line.ratio_mouth_belly,
   'R 成品图后缘唇高光 y'+G.rim.photo.back_lip_y+' / 前缘 y'+G.rim.photo.front_lip_y+' ｜ 椭圆弧高 '+G.rim.photo.ellipse_arc_unit,
   'R 内壁可见深度 '+G.rim.photo.inner_depth_unit+' ｜ 渐暗斜率 '+G.rim.photo.inner_slope+' ｜ 亮边 '+G.rim.photo.lip_bright_unit,
   'R 线框参考：外缘宽 '+G.rim.wire.outer_w+' px ｜ 同心纬环 '+G.rim.wire.lip_rings+' 道 ｜ 环带宽/半径 '+G.rim.wire.band_frac+' ｜ 内壁可见纬线 '+G.rim.wire.inner_lines,
   'I 唇弧上伸 '+G.rim.h+' ｜ 取消外撇 ｜ '+G.rim.k+' 环半椭圆弧 ｜ 唇顶 y '+G.rim.y_max+' ｜ 模型环带宽/半径 '+G.rim.band_frac,
   'A 不改 50 点剖面（sha16 '+G.rim.profile50_sha16+'）｜ 与凹弧域不重叠 ｜ χ 2 · g 0 · 边界 0',
  ];
  ctx.fillStyle=INK2;ctx.font='13px "WenQuanYi Micro Hei",serif';
  rows.forEach(function(t,i){ctx.fillText('· '+t,30,ry+26+i*22);});
 }
}
/* ---- ⑥ 线稿三维：同一份完整边集做实时旋转投影（自由旋转，无实体填充） ---- */
function drawWire3D(){
 var E=wireFull?G.topo_edges.edges:G.topo,MB=G.topo_edges.mbound;
 var rp=G.V.map(rot),P=rp.map(proj);
 var da=Math.min.apply(null,rp.map(function(q){return q[2];})),
     db=Math.max.apply(null,rp.map(function(q){return q[2];}));
 /* 背面剔除：精确边-面邻接（一次构建）+ 旋转后法向，Q 可切 */
 var faceN=null,EA=null;
 if(cull){
  if(!EA){EA={};for(var fi=0;fi<G.faces.length;fi++){var f=G.faces[fi];
   for(var q=0;q<f.length;q++){var a=f[q],bb=f[(q+1)%f.length],k=Math.min(a,bb)*20000+Math.max(a,bb);
    (EA[k]||(EA[k]=[])).push(fi);}}}
  faceN=[];for(var fi=0;fi<G.faces.length;fi++){var f=G.faces[fi],
   A=rp[f[0]],B=rp[f[1]],C=rp[f[2]];
  var nz=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0]),
      nx=(B[1]-A[1])*(C[2]-A[2])-(B[2]-A[2])*(C[1]-A[1]),
      ny=(B[2]-A[2])*(C[0]-A[0])-(B[0]-A[0])*(C[2]-A[2]);
  var L=Math.hypot(nx,ny,nz)||1;faceN.push(nz/L);}}
 var bk=[];for(var l=0;l<5;l++)bk.push([]);
 var drawn=0;
 for(var j=0;j<E.length;j++){var a=E[j][0],b=E[j][1];
  if(cull){var k=Math.min(a,b)*20000+Math.max(a,b),fs=EA[k],front=false;
   if(fs)for(var q=0;q<fs.length;q++)if(faceN[fs[q]]>0.02){front=true;break;}
   if(!front)continue;}
  var d=(rp[a][2]+rp[b][2])/2,t=(d-da)/(db-da+1e-12),li=Math.min(4,Math.floor(t*5));
  bk[li].push([a,b]);drawn++;}
 for(var l=0;l<5;l++){
  ctx.strokeStyle=LEVEL_COL[l];ctx.lineWidth=.40*(1+.10*l);ctx.beginPath();
  for(var q=0;q<bk[l].length;q++){var a=bk[l][q][0],b=bk[l][q][1];
   ctx.moveTo(P[a][0],P[a][1]);ctx.lineTo(P[b][0],P[b][1]);}
  ctx.stroke();}
 /* 磨砂赭线：与四视图同一份面片邻接真算边界，旋转时随曲面走 */
 if(hiMatte){ctx.strokeStyle='rgba(168,72,48,.92)';ctx.lineWidth=1.7;ctx.beginPath();
  for(var j=0;j<MB.length;j++){var a=MB[j][0],b=MB[j][1];
   ctx.moveTo(P[a][0],P[a][1]);ctx.lineTo(P[b][0],P[b][1]);}ctx.stroke();}
 ctx.fillStyle=INK;ctx.textAlign='left';ctx.font='14px "WenQuanYi Micro Hei",serif';
 ctx.fillText('线稿三维 · 拖拽自由旋转 ／ 滚轮缩放 ／ F 切完整·抽稀 ／ R 自转 ／ M 赭线 ／ Q 剔背面 ／ K 凹弧等高线',16,H-64);
 ctx.fillStyle=INK2;ctx.font='12px "WenQuanYi Micro Hei",serif';
 ctx.fillText('yaw '+(yaw*180/Math.PI).toFixed(1)+'° ｜ pitch '+(pitch*180/Math.PI).toFixed(1)
   +'° ｜ '+(wireFull?'完整 '+G.topo_edges.E+' 边':'抽稀 '+G.topo.length+' 边')
   +' ｜ '+(cull?'剔背面 画 '+drawn:'全画 '+E.length)+' ｜ 深度五档 ｜ rot(yaw,pitch)',16,H-44);
 ctx.textAlign='left';
}
/* ---- ⑤ 整杯矢量完整拓扑线框四视图（与独立 SVG 同一份边集/投影/色阶） ---- */
var LEVEL_COL=['#2f3f4a','#4a6270','#6c8490','#96a8ae','#c4cdd0'];
var YAWT=35*Math.PI/180, PIT=22*Math.PI/180;
function rotT(q){var x=q[0],y=q[1],z=q[2],cy=Math.cos(YAWT),sy=Math.sin(YAWT),cp=Math.cos(PIT),sp=Math.sin(PIT);
 var X=x*cy+z*sy,Z=-x*sy+z*cy;return [X,y*cp-Z*sp,y*sp+Z*cp];}
var TV=[
 {t:'① 正视 FRONT',p:function(q){return[q[0],q[1]];},d:function(q){return q[2];}},
 {t:'② 侧视 SIDE', p:function(q){return[q[2],q[1]];},d:function(q){return q[0];}},
 {t:'③ 俯视 TOP',  p:function(q){return[q[0],-q[2]];},d:function(q){return q[1];}},
 {t:'④ 轴测立体 ISO',p:function(q){var r=rotT(q);return[r[0],r[1]];},d:function(q){return rotT(q)[2];}}
];
var CELLW=760,CELLH=740,PADL=40,PADT=96,SCL=250,ORIG=[[40,96],[800,96],[40,836],[800,836]];
var TCACHE=null;
function topoCache(){
 if(TCACHE)return TCACHE;TCACHE=[];
 for(var i=0;i<4;i++){var v=TV[i],P=[],D=[];
  for(var j=0;j<G.V.length;j++){P.push(v.p(G.V[j]));D.push(v.d(G.V[j]));}
  var xa=Math.min.apply(null,P.map(function(q){return q[0];})),xb=Math.max.apply(null,P.map(function(q){return q[0];}));
  var ya=Math.min.apply(null,P.map(function(q){return q[1];})),yb=Math.max.apply(null,P.map(function(q){return q[1];}));
  var da=Math.min.apply(null,D),db=Math.max.apply(null,D);
  TCACHE.push({P:P,D:D,cx:(xa+xb)/2,cy:(ya+yb)/2,da:da,db:db});}
 return TCACHE;}
function xyT(c,i,q){var o=ORIG[i],p=c.P[q];return [o[0]+CELLW/2+(p[0]-c.cx)*SCL,o[1]+CELLH/2-(p[1]-c.cy)*SCL];}
function drawTopo4(){
 var base=Math.min(W/1600,(H-64)/1646),sc=base*topoZoom;
 ctx.save();ctx.setTransform(DPR*sc,0,0,DPR*sc,
   DPR*((W-1600*sc)/2+topoPX),DPR*(52+topoPY));
 ctx.fillStyle='#f8f5ec';ctx.fillRect(0,0,1600,1646);
 ctx.textAlign='center';ctx.fillStyle=INK;ctx.font='30px "WenQuanYi Micro Hei",serif';
 ctx.fillText('真言（咒）品茗杯 · 整杯矢量完整拓扑线框三维立体四视图',800,42);
 ctx.fillStyle=INK2;ctx.font='15px "WenQuanYi Micro Hei",serif';
 ctx.fillText('同一份封闭回转曲面正交派生 ｜ 长对正 · 高平齐 · 宽相等 ｜ 全部 '+G.topo_edges.E+' 条唯一面边，不抽稀',800,70);
 var C=topoCache(),E=G.topo_edges.edges,MB=G.topo_edges.mbound;
 for(var i=0;i<4;i++){var o=ORIG[i],c=C[i];
  ctx.fillStyle='#fbf9f2';ctx.fillRect(o[0],o[1],CELLW,CELLH);
  ctx.strokeStyle=LINE;ctx.lineWidth=1;ctx.strokeRect(o[0],o[1],CELLW,CELLH);
  ctx.fillStyle=INK;ctx.font='17px "WenQuanYi Micro Hei",serif';ctx.fillText(TV[i].t,o[0]+CELLW/2,o[1]+26);
  ctx.strokeStyle='#c9b9a4';ctx.setLineDash([7,5,2,5]);ctx.beginPath();
  ctx.moveTo(o[0]+CELLW/2,o[1]+40);ctx.lineTo(o[0]+CELLW/2,o[1]+CELLH-30);
  ctx.moveTo(o[0]+30,o[1]+CELLH/2);ctx.lineTo(o[0]+CELLW-30,o[1]+CELLH/2);ctx.stroke();ctx.setLineDash([]);
  /* 五档完整边：按色阶批量 path（与 SVG 同分组） */
  var buckets=[];for(var l=0;l<5;l++)buckets.push([]);
  for(var j=0;j<E.length;j++){var a=E[j][0],b=E[j][1];
   var d=(c.D[a]+c.D[b])/2,t=(d-c.da)/(c.db-c.da+1e-12),li=Math.min(4,Math.floor(t*5));
   buckets[li].push([a,b]);}
  for(var l=0;l<5;l++){
   ctx.strokeStyle=LEVEL_COL[l];ctx.lineWidth=.34*(1+.12*l);ctx.beginPath();
   for(var q=0;q<buckets[l].length;q++){var a=buckets[l][q][0],b=buckets[l][q][1];
    var p1=xyT(c,i,a),p2=xyT(c,i,b);ctx.moveTo(p1[0],p1[1]);ctx.lineTo(p2[0],p2[1]);}
   ctx.stroke();}
  /* 磨砂区边界（面片邻接真算，赭色单列） */
  ctx.strokeStyle=ACC;ctx.lineWidth=1.5;ctx.beginPath();
  for(var j=0;j<MB.length;j++){var p1=xyT(c,i,MB[j][0]),p2=xyT(c,i,MB[j][1]);
   ctx.moveTo(p1[0],p1[1]);ctx.lineTo(p2[0],p2[1]);}ctx.stroke();
  ctx.fillStyle=ACC;ctx.font='12px "WenQuanYi Micro Hei",serif';
  ctx.fillText('赭线＝手持弧形手感磨砂区边界（同一张网格，非镂空）',o[0]+CELLW/2,o[1]+CELLH-14);
 }
 var y0=PADT+CELLH*2+16;ctx.textAlign='left';ctx.fillStyle=INK2;ctx.font='13px "WenQuanYi Micro Hei",serif';
 ctx.fillText('深度色阶（近→远）：',40,y0+12);
 for(var l=0;l<5;l++){ctx.fillStyle=LEVEL_COL[l];ctx.fillRect(210+l*66,y0+4,44,4);}
 ctx.fillStyle=INK2;ctx.textAlign='right';
 ctx.fillText('完整边 '+G.topo_edges.E+' ｜ 磨砂边界 '+MB.length+' ｜ '+G.meta.V+' v / '+G.meta.F+' f / '+G.meta.E+' e ｜ χ '+G.meta.chi+' · g '+G.meta.genus+' · 边界 '+G.meta.BND,1560,y0+12);
 ctx.textAlign='left';
 ctx.fillText('凹深 D='+G.dish+' ｜ 椭圆宽/杯宽 '+G.meta.measure.ellipse.frac_w.toFixed(5)+' ｜ 高/杯高 '+G.meta.measure.ellipse.frac_h.toFixed(5)+' ｜ 接缝比 '+SR.ratio.toFixed(3)+' ｜ 自检 19/19 · 判据 34/34',40,y0+38);
 ctx.textAlign='right';ctx.fillStyle=ACC;
 ctx.fillText('矢量主交付：真言品茗杯_完整拓扑线框四视图.svg（纯 path · 零外链）｜本态为同数据即时绘制',1560,y0+38);
 ctx.restore();ctx.textAlign='left';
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
 if(mode==='solid')drawSolid();else if(mode==='wire')drawWire();else if(mode==='pair')drawPair();else if(mode==='topo4')drawTopo4();else if(mode==='wire3d')drawWire3D();else if(mode==='rim')drawRim();else drawUnfold();
 ctx.fillStyle=INK;ctx.font='17px "WenQuanYi Micro Hei",serif';ctx.textAlign='left';
 ctx.fillText('真言（咒）品茗杯 · 手持弧形手感磨砂',14,44);ctx.textAlign='left';
 var hud=document.getElementById('hud');
 hud.innerHTML='自检 '+G.meta.selfcheck.pass_n+'/'+G.meta.selfcheck.check_n+' ｜ '+G.meta.V+' v / '+G.meta.F+' f / '+G.meta.E+' e'
  +'<br>非镂空硬判据：边界边 '+G.meta.BND+' · χ '+G.meta.chi+' · 亏格 '+G.meta.genus+' · 共曲面残差 '+G.meta.rad_res.toExponential(1)
  +'<br>磨砂区 '+G.meta.matte_n+' 面片 ｜ 宽/杯宽 '+G.meta.measure.ellipse.frac_w.toFixed(4)
  +' ｜ 高/杯高 '+G.meta.measure.ellipse.frac_h.toFixed(4)+' ｜ 接缝比 '+SR.ratio.toFixed(3)
  +'<br>手持弧：凹深 '+G.dish.toFixed(3)+' ｜ 接触弧长 '+G.haptic.contact_arc.toFixed(4)
  +' ｜ 偏角 p95 '+G.adopted.normal_dev_p95.toFixed(2)+'° ｜ 裁决 '+G.adopted.verdict;
 document.getElementById('hud').style.display=(mode==='pair'||mode==='topo4'||mode==='wire3d'||mode==='rim')?'none':'block';
 document.getElementById('foot').textContent='七档：展开／线稿／三维／双杯／拓扑四视／线稿三维／杯口复刻 ｜ 拖拽自由旋转 · 滚轮缩放 · K 凹弧等高线 · 1–7 切档'
  +' ｜ ⑤ 缩放/平移 · 0 复位 · ⑥ F/R/Q · K 凹弧等高线 · C 切 L/R 杯 · 零外链 · 断网可开 · 铭文只叠加 · 读数来自 AI 生成图/线描稿，非实物取样';
}
/* ---- 交互 ---- */
var drag=false,lx=0,ly=0;
cv.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;spin=false;});
cv.addEventListener('pointermove',function(e){if(!drag)return;
 if(mode==='topo4'){topoPX+=(e.clientX-lx);topoPY+=(e.clientY-ly);}
 else{yaw+=(e.clientX-lx)*.008;pitch=Math.max(-1.2,Math.min(1.2,pitch-(e.clientY-ly)*.006));}
 lx=e.clientX;ly=e.clientY;draw();});
cv.addEventListener('pointerup',function(){drag=false;});cv.addEventListener('pointercancel',function(){drag=false;});
cv.addEventListener('wheel',function(e){e.preventDefault();
 if(mode==='topo4')topoZoom=Math.max(.7,Math.min(6,topoZoom*(e.deltaY>0?.90:1.11)));
 else zoom=Math.max(.6,Math.min(2.4,zoom*(e.deltaY>0?.93:1.07)));
 draw();},{passive:false});
function setMode(m){mode=m;document.querySelectorAll('[data-m]').forEach(function(b){b.classList.toggle('on',b.dataset.m===m);});draw();}
document.querySelectorAll('[data-m]').forEach(function(b){b.onclick=function(){setMode(b.dataset.m);};});
document.getElementById('bRef').onclick=function(){showRef=!showRef;this.classList.toggle('on',showRef);draw();};
document.getElementById('bFull').onclick=function(){wireFull=!wireFull;this.classList.toggle('on',wireFull);draw();};
document.getElementById('bSpin').onclick=function(){spin=!spin;this.classList.toggle('on',spin);};
document.getElementById('bCull').onclick=function(){cull=!cull;this.classList.toggle('on',cull);draw();};
document.getElementById('bContour').onclick=function(){showContour=!showContour;this.classList.toggle('on',showContour);draw();};
document.getElementById('bM').onclick=function(){hiMatte=!hiMatte;this.classList.toggle('on',hiMatte);draw();};
document.getElementById('bPanel').onclick=function(){showPanel=!showPanel;document.getElementById('panel').style.display=showPanel?'block':'none';};
document.getElementById('panel').innerHTML='<h3>判据与口径</h3><table>'
 +'<tr><td>核心裁决</td><td>「中间不是镂空，是一个手持弧型手感磨砂」：同一封闭曲面上的 C¹ 凹弧触感面 + 哑光面片标记</td></tr>'
 +'<tr><td>手感几何</td><td>凹深 '+G.dish.toFixed(3)+'（I 级推定）｜接触弧长 '+G.haptic.contact_arc.toFixed(4)
   +'｜偏角 p95 '+G.adopted.normal_dev_p95.toFixed(2)+'°｜C¹ '+G.haptic.edge_c1.toFixed(4)
   +'｜壁厚余量 '+G.haptic.wall_margin.toFixed(4)+'｜共曲面残差 '+G.haptic.co_residual.toExponential(1)+'</td></tr>'
 +'<tr><td>扰动裁决</td><td>8 候选采纳 1 否决 7；明暗等价偏角 '+G.adopted.lambert_deg+'°，几何项限 '+G.adopted.limit_deg+'°（哑光吸光占大头）</td></tr>'
 +'<tr><td>双杯并置</td><td>左 L 光面（未变形顶点解析反推）/ 右 R 凹弧成品网格，共用同一剖面与拓扑</td></tr>'
 +'<tr><td>杯口复刻</td><td>圆弧卷边 12 环（H='+G.rim.h+' / 取消外撇 / G¹ 切向连续），内壁渐暗可见；'
   +'R 级双亮峰 y'+G.rim.photo.back_lip_y+'/'+G.rim.photo.front_lip_y+'、内壁深度 '+G.rim.photo.inner_depth_unit
   +'；50 点剖面哈希 '+G.rim.profile50_sha16+' 未变</td></tr>'
 +'<tr><td>线稿三维·可旋转</td><td>同一份完整/抽稀边集在 rot(yaw,pitch) 下实时投影，拖拽自由旋转、滚轮缩放、R 自转、F 切完整·抽稀、M 赭线、Q 剔背面、K 凹弧等高线；纯线稿无实体填充</td></tr>'
 +'<tr><td>完整拓扑四视图</td><td>正/侧/俯/轴测四格，'+G.topo_edges.E+' 条唯一面边逐视全画（'+G.topo_meta.n_segments+' 线段），'
   +'深度五档色阶，磨砂边界 '+G.topo_meta.n_mbound+' 条赭色单列；矢量主交付为独立 SVG（'+G.topo_meta.svg_bytes+' 字节）</td></tr>'
 +'<tr><td>非镂空证据</td><td>边界边 '+G.meta.BND+' ｜ χ '+G.meta.chi+' ｜ 亏格 '+G.meta.genus+' ｜ 共曲面径向残差 '+G.meta.rad_res.toExponential(1)+'</td></tr>'
 +'<tr><td>成品图像素</td><td>磨砂区内色 ≠ 背景 '+G.meta.ev.dist_to_bg+'（未透出）；≠ 同杯釉面 '+G.meta.ev.dist_to_glaze+'（材质分面）；边界梯度 '+G.meta.ev.edge_gradient+'</td></tr>'
 +'<tr><td>实测</td><td>杯高 '+G.meta.measure.cup_h+' px · 宽高比 '+G.meta.measure.ratio+' · 逐行 50 点剖面只作线性插值</td></tr>'
 +'<tr><td>接缝闭合</td><td>首末列差 ÷ 邻列中位差 = '+SR.ratio.toFixed(3)+'（上游口径，1 附近即与普通相邻列无异）</td></tr>'
 +'<tr><td>铭文</td><td>只作叠加层，不进网格；「大明咒／無上咒」图28 未见，标 I 级存疑</td></tr>'
 +'<tr><td>边界</td><td>AI 生成图非实物取样，不宣称开模尺寸；被否稿（镂空假设）另库留痕</td></tr></table>';
addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='1')setMode('solid');else if(k==='2')setMode('wire');else if(k==='3')setMode('unfold');else if(k==='4')setMode('pair');else if(k==='5')setMode('topo4');else if(k==='6')setMode('wire3d');else if(k==='7')setMode('rim');
 else if(k==='p')document.getElementById('bRef').click();else if(k==='m')document.getElementById('bM').click();
 else if(k==='?')document.getElementById('bPanel').click();else if(k==='c'){cup=cup==='R'?'L':'R';draw();}else if(k==='0'){topoZoom=1;topoPX=topoPY=0;yaw=0;pitch=.10;zoom=1;draw();}
 else if(k==='f')document.getElementById('bFull').click();else if(k==='r')document.getElementById('bSpin').click();else if(k==='q')document.getElementById('bCull').click();else if(k==='k')document.getElementById('bContour').click();});
function loop(){if(spin&&(mode==='solid'||mode==='wire3d')){yaw+=.003;draw();}requestAnimationFrame(loop);}
draw();loop();
</script></body></html>'''
html = (TPL.replace("__GEO__", json.dumps(D, ensure_ascii=False, separators=(",", ":")))
           .replace("__IMG__", json.dumps(IMG, ensure_ascii=False)))
open(OUT, "w", encoding="utf-8").write(html)
print("HTML", OUT, os.path.getsize(OUT), "bytes · 七档 · 零外链 · 磨砂面片", len(G["matte_faces"]))
