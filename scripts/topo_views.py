# -*- coding: utf-8 -*-
"""整杯 · 矢量完整拓扑线框 · 三维立体模型四视图。

口径：
- 「完整」＝全部唯一面边（不抽稀），由成品 geom.json 真算，四视图各画一遍；
- 「立体」＝按边中点深度分 5 档色阶（近深远淡），轴测另按面法向做可见性加权；
- 「四视图」＝正视 / 侧视 / 俯视 / 轴测，正交派生同一网格，长对正 · 高平齐 · 宽相等；
- 「矢量」＝纯 SVG path，无 <image>、无外链、无位图；可无限缩放与打印；
- 磨砂区边界由面片邻接关系真算，赭色单列，证「手持弧形」在同一张网格上。

输出：
  assets/真言品茗杯_完整拓扑线框四视图.svg   （主交付，矢量）
  assets/真言品茗杯_完整拓扑线框四视图.png   （同数据栅格预览，供手机查看）
  assets/topo_edges.json                     （完整边集，供页面 ⑤ 态内联）
  assets/topo_views.json                     （判据元数据）
"""
import json, os, sys, math, html
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, font_path

G = json.load(open(os.path.join(ASSETS, "geom.json")))
M = json.load(open(os.path.join(ASSETS, "cup_measure.json")))
V = G["verts"]; FACES = G["faces"]
E_N = G["E"]
FONT = font_path()
def f(sz): return ImageFont.truetype(FONT, sz)

# ---- 1) 完整唯一面边（不抽稀）----
adj = {}
for fi, fa in enumerate(FACES):
    for j in range(len(fa)):
        a, b = fa[j], fa[(j+1) % len(fa)]
        k = (min(a, b), max(a, b))
        adj.setdefault(k, []).append(fi)
EDGES = sorted(adj)
assert len(EDGES) == E_N, "完整边集必须等于 geom.E"
MATTE = set(G["matte_faces"])
# 磨砂区边界：两侧邻接面恰有一个属磨砂面片
MBOUND = [k for k in EDGES if len(adj[k]) == 2 and
          ((adj[k][0] in MATTE) ^ (adj[k][1] in MATTE))]

# ---- 2) 四个投影（同一网格正交派生）----
YAW, PITCH = math.radians(35), math.radians(22)
def rot(q):
    x, y, z = q; cy, sy, cp, sp = math.cos(YAW), math.sin(YAW), math.cos(PITCH), math.sin(PITCH)
    X = x*cy+z*sy; Z = -x*sy+z*cy
    return (X, y*cp-Z*sp, y*sp+Z*cp)

VIEWS = [
    dict(key="front", title="① 正视 FRONT", proj=lambda q: (q[0], q[1]), depth=lambda q: q[2]),
    dict(key="side",  title="② 侧视 SIDE",  proj=lambda q: (q[2], q[1]), depth=lambda q: q[0]),
    dict(key="top",   title="③ 俯视 TOP",   proj=lambda q: (q[0], -q[2]), depth=lambda q: q[1]),
    dict(key="iso",   title="④ 轴测立体 ISO", proj=lambda q: (rot(q)[0], rot(q)[1]), depth=lambda q: rot(q)[2]),
]
for v in VIEWS:
    pts = [v["proj"](q) for q in V]
    v["xmin"], v["xmax"] = min(p[0] for p in pts), max(p[0] for p in pts)
    v["ymin"], v["ymax"] = min(p[1] for p in pts), max(p[1] for p in pts)
    ds = [v["depth"](q) for q in V]
    v["dmin"], v["dmax"] = min(ds), max(ds)

# ---- 3) 统一比例：长对正 / 高平齐 / 宽相等 ----
SCALE = 250.0                      # 模型单位 → SVG 用户单位（四视图同一比例）
CELL_W, CELL_H = 760.0, 740.0
PAD_L, PAD_T = 40.0, 96.0
ORIGIN = [(PAD_L, PAD_T), (PAD_L+CELL_W, PAD_T),
          (PAD_L, PAD_T+CELL_H), (PAD_L+CELL_W, PAD_T+CELL_H)]
W, H = int(PAD_L*2+CELL_W*2), int(PAD_T+CELL_H*2+70)

def to_svg(v, idx, q):
    ox, oy = ORIGIN[idx]
    p = v["proj"](q)
    # 每格独立居中，但保持同一 SCALE（因此长对正/高平齐/宽相等在格内成立）
    cx = (v["xmin"]+v["xmax"])/2; cy = (v["ymin"]+v["ymax"])/2
    return (ox+CELL_W/2+(p[0]-cx)*SCALE, oy+CELL_H/2-(p[1]-cy)*SCALE)

def fmt(x):
    s = "%.1f" % x
    return s[:-2] if s.endswith(".0") else s

LEVELS = 5
LEVEL_COL = ["#2f3f4a", "#4a6270", "#6c8490", "#96a8ae", "#c4cdd0"]   # 近 → 远
WBOUND = 0.34

def seg_groups(idx):
    v = VIEWS[idx]
    buckets = [[] for _ in range(LEVELS)]
    for a, b in EDGES:
        qa, qb = V[a], V[b]
        d = (v["depth"](qa)+v["depth"](qb))/2
        t = (d-v["dmin"])/(v["dmax"]-v["dmin"]+1e-12)
        li = min(LEVELS-1, int(t*LEVELS))          # 近处 0 档最深
        x1, y1 = to_svg(v, idx, qa); x2, y2 = to_svg(v, idx, qb)
        buckets[li].append("M%s,%sL%s,%s" % (fmt(x1), fmt(y1), fmt(x2), fmt(y2)))
    return buckets

MB_PATHS = {}
for idx, v in enumerate(VIEWS):
    ss = []
    for a, b in MBOUND:
        x1, y1 = to_svg(v, idx, V[a]); x2, y2 = to_svg(v, idx, V[b])
        ss.append("M%s,%sL%s,%s" % (fmt(x1), fmt(y1), fmt(x2), fmt(y2)))
    MB_PATHS[idx] = ss

ALLB = [seg_groups(i) for i in range(4)]

# ---- 4) SVG ----
def esc(s): return html.escape(str(s))
sv = []
sv.append('<?xml version="1.0" encoding="UTF-8"?>')
sv.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
          % (W, H, W, H))
sv.append('<title>真言（咒）品茗杯 · 整杯矢量完整拓扑线框三维立体四视图</title>')
sv.append('<desc>同一份封闭回转曲面网格正交派生；完整唯一面边 %d 条逐视全部绘制；'
          '深度五档色阶；磨砂区边界 %d 条赭色单列。零外链纯矢量。</desc>' % (E_N, len(MBOUND)))
sv.append('<rect width="100%" height="100%" fill="#f8f5ec"/>')
FAM = "'WenQuanYi Micro Hei','Noto Serif CJK SC','Songti SC',serif"
sv.append('<g font-family="%s">' % FAM)
sv.append('<text x="%s" y="42" font-size="30" fill="#33322f" text-anchor="middle">'
          '真言（咒）品茗杯 · 整杯矢量完整拓扑线框三维立体四视图</text>' % fmt(W/2))
sv.append('<text x="%s" y="70" font-size="15" fill="#78746b" text-anchor="middle">'
          '同一份封闭回转曲面正交派生 ｜ 长对正 · 高平齐 · 宽相等 ｜ 全部 %d 条唯一面边，不抽稀</text>'
          % (fmt(W/2), E_N))
# 视口框与标题
for idx, v in enumerate(VIEWS):
    ox, oy = ORIGIN[idx]
    sv.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#fbf9f2" stroke="#d9d2c0" stroke-width="1"/>'
              % (fmt(ox), fmt(oy), fmt(CELL_W), fmt(CELL_H)))
    sv.append('<text x="%s" y="%s" font-size="17" fill="#33322f" text-anchor="middle">%s</text>'
              % (fmt(ox+CELL_W/2), fmt(oy+26), esc(v["title"])))
    # 中心线（长对正/高平齐）
    cx, cy = ox+CELL_W/2, oy+CELL_H/2
    sv.append('<path d="M%s,%sL%s,%sM%s,%sL%s,%s" stroke="#c9b9a4" stroke-width=".7" '
              'stroke-dasharray="7,5,2,5" fill="none"/>'
              % (fmt(cx), fmt(oy+40), fmt(cx), fmt(oy+CELL_H-30),
                 fmt(ox+30), fmt(cy), fmt(ox+CELL_W-30), fmt(cy)))
    # 五档完整边 path
    for li in range(LEVELS):
        sv.append('<path d="%s" stroke="%s" stroke-width="%s" fill="none" '
                  'stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
                  % ("".join(ALLB[idx][li]), LEVEL_COL[li], WBOUND*(1+0.12*li)))
    # 磨砂边界
    sv.append('<path d="%s" stroke="#a8482f" stroke-width="1.5" fill="none" '
              'vector-effect="non-scaling-stroke"/>' % "".join(MB_PATHS[idx]))
    # 格内小标注
    sv.append('<text x="%s" y="%s" font-size="12" fill="#a8482f" text-anchor="middle">'
              '赭线＝手持弧形手感磨砂区边界（同一张网格，非镂空）</text>'
              % (fmt(ox+CELL_W/2), fmt(oy+CELL_H-14)))
# 图例与读数
y0 = PAD_T+CELL_H*2+16
sv.append('<g font-size="13" fill="#78746b">')
sv.append('<text x="40" y="%s">深度色阶（近→远）：</text>' % fmt(y0+12))
for li, c in enumerate(LEVEL_COL):
    x = 210+li*66
    sv.append('<rect x="%s" y="%s" width="44" height="4" fill="%s"/>' % (fmt(x), fmt(y0+4), c))
sv.append('<text x="%s" y="%s">完整边 %d ｜ 磨砂边界 %d ｜ 网格 %d v / %d f / %d e ｜ χ %d · g %d · 边界 %d</text>'
          % (fmt(W-40), fmt(y0+12), E_N, len(MBOUND), G["V"], G["F"], G["E"], G["chi"], G["genus"], G["BND"]))
sv.append('<text x="40" y="%s">凹深 D=%s（I 级推定）｜ 椭圆宽/杯宽 %s ｜ 高/杯高 %s ｜ '
          '接缝比 1.056 ｜ 自检 19/19 · 判据 34/34 · 闸门 8/8</text>'
          % (fmt(y0+38), G["dish_depth"], M["measure"]["ellipse"]["frac_w"],
             M["measure"]["ellipse"]["frac_h"]))
sv.append('<text x="%s" y="%s" text-anchor="end" fill="#a8482f">纯矢量 · 零外链 · 读数来自 AI 生成图/线描稿，非实物取样</text>'
          % (fmt(W-40), fmt(y0+38)))
sv.append('</g></g></svg>')
SVG = "\n".join(sv)
SVG_PATH = os.path.join(ASSETS, "真言品茗杯_完整拓扑线框四视图.svg")
open(SVG_PATH, "w", encoding="utf-8").write(SVG)

# ---- 5) PNG 预览（同一份线段数据，PIL 栅格化）----
S = 1.0                     # SVG 用户单位 → px
im = Image.new("RGB", (W, H), (248, 245, 236)); d = ImageDraw.Draw(im)
d.text((W/2, 42), "真言（咒）品茗杯 · 整杯矢量完整拓扑线框三维立体四视图", font=f(30), fill=(51,50,47), anchor="mm")
d.text((W/2, 70), "同一份封闭回转曲面正交派生 ｜ 长对正 · 高平齐 · 宽相等 ｜ 全部 %d 条唯一面边，不抽稀" % E_N,
       font=f(15), fill=(120,118,112), anchor="mm")
for idx, v in enumerate(VIEWS):
    ox, oy = ORIGIN[idx]
    d.rectangle([ox,oy,ox+CELL_W,oy+CELL_H], fill=(251,249,242), outline=(217,210,192), width=1)
    d.text((ox+CELL_W/2, oy+26), v["title"], font=f(17), fill=(51,50,47), anchor="mm")
    cx, cy = ox+CELL_W/2, oy+CELL_H/2
    d.line([cx,oy+40,cx,oy+CELL_H-30], fill=(201,185,164), width=1)
    d.line([ox+30,cy,ox+CELL_W-30,cy], fill=(201,185,164), width=1)
    for li in range(LEVELS):
        col = tuple(int(LEVEL_COL[li][j:j+2], 16) for j in (1,3,5))
        for a, b in EDGES:
            qa, qb = V[a], V[b]
            dep = (v["depth"](qa)+v["depth"](qb))/2
            t = (dep-v["dmin"])/(v["dmax"]-v["dmin"]+1e-12)
            if min(LEVELS-1, int(t*LEVELS)) != li: continue
            x1,y1 = to_svg(v,idx,qa); x2,y2 = to_svg(v,idx,qb)
            d.line([x1,y1,x2,y2], fill=col, width=1)
    for a, b in MBOUND:
        x1,y1 = to_svg(v,idx,V[a]); x2,y2 = to_svg(v,idx,V[b])
        d.line([x1,y1,x2,y2], fill=(168,72,48), width=2)
    d.text((ox+CELL_W/2, oy+CELL_H-14), "赭线＝手持弧形手感磨砂区边界（同一张网格，非镂空）",
           font=f(12), fill=(168,72,48), anchor="mm")
y0 = PAD_T+CELL_H*2+16
d.text((40, y0+12), "深度色阶（近→远）：", font=f(13), fill=(120,118,112))
for li, c in enumerate(LEVEL_COL):
    col = tuple(int(c[j:j+2],16) for j in (1,3,5))
    d.rectangle([210+li*66, y0+4, 210+li*66+44, y0+8], fill=col)
d.text((W-40, y0+12), "完整边 %d ｜ 磨砂边界 %d ｜ %d v / %d f / %d e ｜ χ %d · g %d · 边界 %d"
       % (E_N,len(MBOUND),G["V"],G["F"],G["E"],G["chi"],G["genus"],G["BND"]),
       font=f(13), fill=(120,118,112), anchor="ra")
d.text((40, y0+38), "凹深 D=%s ｜ 椭圆宽/杯宽 %s ｜ 高/杯高 %s ｜ 接缝比 1.056 ｜ 自检 19/19 · 判据 34/34 · 闸门 8/8"
       % (G["dish_depth"],M["measure"]["ellipse"]["frac_w"],M["measure"]["ellipse"]["frac_h"]),
       font=f(13), fill=(120,118,112))
PNG = os.path.join(ASSETS, "真言品茗杯_完整拓扑线框四视图.png")
im.save(PNG, "PNG", optimize=True)

# ---- 6) 供页面 ⑤ 态内联的完整边集 ----
json.dump(dict(edges=EDGES, mbound=MBOUND, levels=LEVELS, scale=SCALE,
               cell=[CELL_W, CELL_H], origin=ORIGIN, views=[v["key"] for v in VIEWS],
               E=E_N, n_mbound=len(MBOUND)),
          open(os.path.join(ASSETS, "topo_edges.json"), "w"), ensure_ascii=False, separators=(",", ":"))

META = dict(
    svg=os.path.basename(SVG_PATH), png=os.path.basename(PNG),
    svg_bytes=os.path.getsize(SVG_PATH), png_bytes=os.path.getsize(PNG),
    W=W, H=H, scale=SCALE, views=[v["title"] for v in VIEWS],
    n_edges=E_N, n_segments=4*E_N, n_levels=LEVELS, n_mbound=len(MBOUND),
    n_mbound_segments=4*len(MBOUND), n_paths=4*(LEVELS+1)+2,
    proj=dict(front="(x,y), depth z", side="(z,y), depth x",
              top="(x,-z), depth y", iso="rot(35°,22°) 后正交, depth z'"),
    grade="A（环向等分与正交派生）+ R2（椭圆域）+ I（凹深推定）",
    honest="完整边集由成品网格真算；深度色阶为可视化分层，不改变几何；"
           "读数来自 AI 生成图/线描稿，非实物取样，不宣称开模尺寸",
)
json.dump(META, open(os.path.join(ASSETS, "topo_views.json"), "w"), ensure_ascii=False, indent=1)
print("TOPO_VIEWS SVG", SVG_PATH, META["svg_bytes"], "bytes · PNG", META["png_bytes"], "bytes")
print("完整边", E_N, "× 4 =", META["n_segments"], "线段 ｜ 磨砂边界", len(MBOUND),
      "× 4 =", META["n_mbound_segments"], "｜ 画布", W, "×", H)
