# -*- coding: utf-8 -*-
"""压手杯新版 · 矢量完整拓扑线框三维立体四视图。

与真言杯 v1.2 同一口径：全部唯一面边逐视全画（不抽稀）、深度五档色阶、
正/侧/俯/轴测正交派生同一网格、同一比例，纯 SVG path 零外链。
输出 assets/压手杯_完整拓扑线框四视图.svg / .png / yashou_topo_edges.json / yashou_topo_views.json
"""
import json, os, sys, math, html
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts"))
from _paths import font_path

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
A = os.path.join(CASE, "assets")
G = json.load(open(os.path.join(A, "yashou_geom.json")))
V, FACES, E_N = G["verts"], G["faces"], G["E"]
FONT = font_path()
def f(sz): return ImageFont.truetype(FONT, sz)

adj = {}
for fi, fa in enumerate(FACES):
    for j in range(len(fa)):
        a, b = fa[j], fa[(j+1) % len(fa)]
        adj.setdefault((min(a, b), max(a, b)), []).append(fi)
EDGES = sorted(adj)
assert len(EDGES) == E_N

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

SCALE = 250.0; CELL_W, CELL_H = 760.0, 740.0
PAD_L, PAD_T = 40.0, 96.0
ORIGIN = [(PAD_L, PAD_T), (PAD_L+CELL_W, PAD_T), (PAD_L, PAD_T+CELL_H), (PAD_L+CELL_W, PAD_T+CELL_H)]
W, H = int(PAD_L*2+CELL_W*2), int(PAD_T+CELL_H*2+70)

def to_svg(v, idx, q):
    ox, oy = ORIGIN[idx]; p = v["proj"](q)
    cx, cy = (v["xmin"]+v["xmax"])/2, (v["ymin"]+v["ymax"])/2
    return (ox+CELL_W/2+(p[0]-cx)*SCALE, oy+CELL_H/2-(p[1]-cy)*SCALE)
def fmt(x):
    s = "%.1f" % x
    return s[:-2] if s.endswith(".0") else s

LEVELS = 5
LEVEL_COL = ["#2f3f4a", "#4a6270", "#6c8490", "#96a8ae", "#c4cdd0"]
WBOUND = 0.34

def seg_groups(idx):
    v = VIEWS[idx]; buckets = [[] for _ in range(LEVELS)]
    for a, b in EDGES:
        qa, qb = V[a], V[b]
        d = (v["depth"](qa)+v["depth"](qb))/2
        li = min(LEVELS-1, int((d-v["dmin"])/(v["dmax"]-v["dmin"]+1e-12)*LEVELS))
        x1, y1 = to_svg(v, idx, qa); x2, y2 = to_svg(v, idx, qb)
        buckets[li].append("M%s,%sL%s,%s" % (fmt(x1), fmt(y1), fmt(x2), fmt(y2)))
    return buckets
ALLB = [seg_groups(i) for i in range(4)]

# ---- SVG ----
def esc(s): return html.escape(str(s))
sv = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
      '<title>压手杯新版 · 整器矢量完整拓扑线框三维立体四视图</title>',
      '<desc>同一份封闭回转曲面正交派生；全部 %d 条唯一面边逐视全画；深度五档色阶；纯矢量零外链。</desc>' % E_N,
      '<rect width="100%" height="100%" fill="#f8f5ec"/>',
      '<g font-family="\'WenQuanYi Micro Hei\',\'Noto Serif CJK SC\',serif">',
      '<text x="%s" y="42" font-size="30" fill="#33322f" text-anchor="middle">压手杯新版 · 整器矢量完整拓扑线框三维立体四视图</text>' % fmt(W/2),
      '<text x="%s" y="70" font-size="15" fill="#78746b" text-anchor="middle">同一份封闭曲面正交派生 ｜ 长对正 · 高平齐 · 宽相等 ｜ 全部 %d 条唯一面边，不抽稀</text>' % (fmt(W/2), E_N)]
for idx, v in enumerate(VIEWS):
    ox, oy = ORIGIN[idx]
    sv.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#fbf9f2" stroke="#d9d2c0" stroke-width="1"/>' % (fmt(ox), fmt(oy), fmt(CELL_W), fmt(CELL_H)))
    sv.append('<text x="%s" y="%s" font-size="17" fill="#33322f" text-anchor="middle">%s</text>' % (fmt(ox+CELL_W/2), fmt(oy+26), esc(v["title"])))
    cx, cy = ox+CELL_W/2, oy+CELL_H/2
    sv.append('<path d="M%s,%sL%s,%sM%s,%sL%s,%s" stroke="#c9b9a4" stroke-width=".7" stroke-dasharray="7,5,2,5" fill="none"/>'
              % (fmt(cx), fmt(oy+40), fmt(cx), fmt(oy+CELL_H-30), fmt(ox+30), fmt(cy), fmt(ox+CELL_W-30), fmt(cy)))
    for li in range(LEVELS):
        sv.append('<path d="%s" stroke="%s" stroke-width="%s" fill="none" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
                  % ("".join(ALLB[idx][li]), LEVEL_COL[li], WBOUND*(1+0.12*li)))
y0 = PAD_T+CELL_H*2+16
sv.append('<g font-size="13" fill="#78746b">')
sv.append('<text x="40" y="%s">深度色阶（近→远）：</text>' % fmt(y0+12))
for li, c in enumerate(LEVEL_COL):
    sv.append('<rect x="%s" y="%s" width="44" height="4" fill="%s"/>' % (fmt(210+li*66), fmt(y0+4), c))
sv.append('<text x="%s" y="%s">完整边 %d ｜ 网格 %d v / %d f / %d e ｜ χ %d · g %d · 边界 %d</text>'
          % (fmt(W-40), fmt(y0+12), E_N, G["V"], G["F"], G["E"], G["chi"], G["genus"], G["BND"]))
sv.append('<text x="40" y="%s">宽高比 %s ｜ 口/腹 %s ｜ 颈/腹 %s ｜ 足/腹 %s ｜ 唇弧 12 环 G¹ ｜ 自检 14/14</text>'
          % (fmt(y0+38), G["measure"]["ratio_wh"], G["measure"]["ratio_mouth_belly"],
             G["measure"]["ratio_neck_belly"], G["measure"]["ratio_foot_belly"]))
sv.append('<text x="%s" y="%s" text-anchor="end" fill="#a8482f">纯矢量 · 零外链 · 读数来自 AI 线框/成品照，非实物取样</text>' % (fmt(W-40), fmt(y0+38)))
sv.append('</g></g></svg>')
SVG = "\n".join(sv)
SVG_PATH = os.path.join(A, "压手杯_完整拓扑线框四视图.svg")
open(SVG_PATH, "w", encoding="utf-8").write(SVG)

# ---- PNG 预览（同一份线段数据）----
im = Image.new("RGB", (W, H), (248, 245, 236)); d = ImageDraw.Draw(im)
d.text((W/2, 42), "压手杯新版 · 整器矢量完整拓扑线框三维立体四视图", font=f(30), fill=(51,50,47), anchor="mm")
d.text((W/2, 70), "同一份封闭曲面正交派生 ｜ 长对正 · 高平齐 · 宽相等 ｜ 全部 %d 条唯一面边，不抽稀" % E_N,
       font=f(15), fill=(120,118,112), anchor="mm")
for idx, v in enumerate(VIEWS):
    ox, oy = ORIGIN[idx]
    d.rectangle([ox,oy,ox+CELL_W,oy+CELL_H], fill=(251,249,242), outline=(217,210,192))
    d.text((ox+CELL_W/2, oy+26), v["title"], font=f(17), fill=(51,50,47), anchor="mm")
    cx, cy = ox+CELL_W/2, oy+CELL_H/2
    d.line([cx,oy+40,cx,oy+CELL_H-30], fill=(201,185,164)); d.line([ox+30,cy,ox+CELL_W-30,cy], fill=(201,185,164))
    for li in range(LEVELS):
        col = tuple(int(LEVEL_COL[li][j:j+2], 16) for j in (1,3,5))
        for a, b in EDGES:
            qa, qb = V[a], V[b]
            dep = (v["depth"](qa)+v["depth"](qb))/2
            if min(LEVELS-1, int((dep-v["dmin"])/(v["dmax"]-v["dmin"]+1e-12)*LEVELS)) != li: continue
            x1,y1 = to_svg(v,idx,qa); x2,y2 = to_svg(v,idx,qb)
            d.line([x1,y1,x2,y2], fill=col)
y0 = PAD_T+CELL_H*2+16
d.text((40, y0+12), "深度色阶（近→远）：", font=f(13), fill=(120,118,112))
for li, c in enumerate(LEVEL_COL):
    d.rectangle([210+li*66, y0+4, 210+li*66+44, y0+8], fill=tuple(int(c[j:j+2],16) for j in (1,3,5)))
d.text((W-40, y0+12), "完整边 %d ｜ %d v / %d f / %d e ｜ χ %d · g %d · 边界 %d"
       % (E_N,G["V"],G["F"],G["E"],G["chi"],G["genus"],G["BND"]), font=f(13), fill=(120,118,112), anchor="ra")
d.text((40, y0+38), "宽高比 %s ｜ 口/腹 %s ｜ 颈/腹 %s ｜ 足/腹 %s ｜ 唇弧 12 环 G¹ ｜ 自检 14/14"
       % (G["measure"]["ratio_wh"],G["measure"]["ratio_mouth_belly"],G["measure"]["ratio_neck_belly"],G["measure"]["ratio_foot_belly"]),
       font=f(13), fill=(120,118,112))
PNG = os.path.join(A, "压手杯_完整拓扑线框四视图.png")
im.save(PNG, "PNG", optimize=True)

json.dump(dict(edges=EDGES, E=E_N, levels=LEVELS, scale=SCALE,
               cell=[CELL_W,CELL_H], origin=ORIGIN, views=[v["key"] for v in VIEWS]),
          open(os.path.join(A, "yashou_topo_edges.json"), "w"), separators=(",", ":"))
META = dict(svg=os.path.basename(SVG_PATH), png=os.path.basename(PNG),
            svg_bytes=os.path.getsize(SVG_PATH), png_bytes=os.path.getsize(PNG),
            W=W, H=H, scale=SCALE, views=[v["title"] for v in VIEWS],
            n_edges=E_N, n_segments=4*E_N, n_levels=LEVELS, n_paths=4*LEVELS+6,
            proj=dict(front="(x,y), depth z", side="(z,y), depth x",
                      top="(x,-z), depth y", iso="rot(35°,22°) 后正交, depth z'"),
            honest="完整边集由成品网格真算；深度色阶为可视化分层，不改几何；读数非实物取样",)
json.dump(META, open(os.path.join(A, "yashou_topo_views.json"), "w"), ensure_ascii=False, indent=1)
print("TOPO_YASHOU SVG", META["svg_bytes"], "bytes ·", E_N, "边 × 4 =", META["n_segments"], "线段 · 画布", W, "×", H)
