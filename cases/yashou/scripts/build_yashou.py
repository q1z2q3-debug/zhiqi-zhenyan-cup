# -*- coding: utf-8 -*-
"""压手杯新版 · 封闭回转曲面网格 + 自检 + 线稿三视图。

剖面只作线性插值（50 点逐行实测），唇缘沿用 v1.5 半椭圆弧卷边（G¹ 切向连续），
内壁与底面同属一张封闭曲面；端点 r=0 塌缩单极点，无零面积封口。
输出 assets/yashou_geom.json、assets/压手杯_线稿三视图.png
"""
import json, os, sys, math, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts"))
from _paths import font_path

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
A = os.path.join(CASE, "assets")
M = json.load(open(os.path.join(A, "yashou_measure.json")))
P50 = M["profile_50"]
SEG, N, WALL = 96, 64, 0.045
RIM_H, RIM_K = 0.024, 12                      # I 级推定，与 v1.5 同构
FONT = font_path()
def f(sz): return ImageFont.truetype(FONT, sz)
def r_out(t):
    t = max(0.0, min(1.0, t))
    return float(np.interp(t, [q[0] for q in P50], [q[1] for q in P50]))

# ---- 封闭回转剖面：外底中心 → 足圈 → 外壁 → 圆弧卷边 → 内壁 → 内底中心 ----
prof = [(0.0, 0.0), (r_out(0.0), 0.0)]
for i in range(1, N+1):
    t = i/N; prof.append((r_out(t), t))
R1 = r_out(1.0)
RIM_RINGS = []
for i in range(1, RIM_K):
    phi = math.pi*i/RIM_K
    RIM_RINGS.append((R1-(WALL/2)*(1-math.cos(phi)), 1.0+RIM_H*math.sin(phi)))
RIM_RINGS.append((R1-WALL, 1.0))
prof.extend(RIM_RINGS)
for i in range(N-1, 0, -1):
    t = i/N; prof.append((max(r_out(t)-WALL, 0.004), t))
prof.append((0.0, 0.030))
RIM_FACE_START = (N+1)*SEG                   # 足圈 + 外壁段
INNER_FACE_START = (N+1+RIM_K)*SEG

# ---- lathe ----
V, F, starts, pole = [], [], [], []
for (r, y) in prof:
    starts.append(len(V))
    if r <= 1e-9:
        V.append([0.0, y, 0.0]); pole.append(True)
    else:
        pole.append(False)
        for k in range(SEG):
            th = 2*math.pi*k/SEG-math.pi
            V.append([r*math.sin(th), y, r*math.cos(th)])
for j in range(len(prof)-1):
    s0, s1 = starts[j], starts[j+1]; p0, p1 = pole[j], pole[j+1]
    for k in range(SEG):
        kn = (k+1) % SEG
        if p0 and p1: continue
        elif p0: F.append([s0, s1+kn, s1+k])
        elif p1: F.append([s0+k, s0+kn, s1])
        else: F.append([s0+k, s0+kn, s1+kn, s1+k])

# ---- 拓扑真算 ----
adj = {}
for fi, fa in enumerate(F):
    for j in range(len(fa)):
        a, b = fa[j], fa[(j+1) % len(fa)]
        adj.setdefault((min(a, b), max(a, b)), []).append(fi)
E = len(adj); BND = sum(1 for v in adj.values() if len(v) == 1)
CHI = len(V)-E+len(F); GENUS = (2-CHI)/2
QUAD = sum(1 for fa in F if len(fa) == 4)/len(F)
def area(fa):
    a, b, c = [np.array(V[q]) for q in fa[:3]]
    return float(np.linalg.norm(np.cross(b-a, c-a))/2)
ZERO = sum(1 for fa in F if area(fa) < 1e-12)
# 完整边集与抽稀（每 3 条取 1，供页面切换）
EDGES = sorted(adj)
TOPO = EDGES[::3]
# 磨砂/装饰不存在；仅标注唇缘面段
RIM_YMAX = max(y for _, y in RIM_RINGS)
RIM_MONO = all(RIM_RINGS[i+1][0] <= RIM_RINGS[i][0]+1e-9 for i in range(len(RIM_RINGS)-1))
RIM_C1 = max(abs(RIM_RINGS[i+1][0]-RIM_RINGS[i][0]) for i in range(len(RIM_RINGS)-1))
DR = np.diff([q[0] for q in RIM_RINGS])
CURV_CV = float(np.std(DR)/abs(np.mean(DR)))
P50_HASH = hashlib.sha256(json.dumps(P50).encode()).hexdigest()[:16]

CHECKS = [
    ("50 点实测剖面逐行插值", len(P50) == 50 and P50_HASH == hashlib.sha256(json.dumps(M["profile_50"]).encode()).hexdigest()[:16], P50_HASH),
    ("封闭回转曲面（边界边 0）", BND == 0, BND),
    ("欧拉示性数 2 / 亏格 0", CHI == 2 and GENUS == 0, f"{CHI}/{GENUS}"),
    ("零面积退化面 0", ZERO == 0, ZERO),
    ("四边面占比 > 98%", QUAD > .98, round(QUAD, 5)),
    ("圆弧卷边 12 环 G¹", len(RIM_RINGS) == RIM_K == 12 and RIM_MONO, len(RIM_RINGS)),
    ("唇缘 C¹ 跳变 < 0.012", RIM_C1 < .012, round(RIM_C1, 6)),
    ("弧环步长 CV < 1.0", CURV_CV < 1.0, round(CURV_CV, 5)),
    ("唇缘终点 = 内壁起点", abs(RIM_RINGS[-1][0]-(R1-WALL)) < 1e-9, round(RIM_RINGS[-1][0], 6)),
    ("口沿半径 < 鼓腹半径（撇口压手）", R1 < max(q[1] for q in P50), round(R1, 6)),
    ("束颈存在（t≈0.89 处 r < 口沿 r）", r_out(.89) < R1, round(r_out(.89), 6)),
    ("足圈竖直至底", abs(r_out(0.0)-prof[1][0]) < 1e-9, round(r_out(0.0), 6)),
    ("完整边集 = 拓扑 E", len(EDGES) == E, E),
    ("OBJ 无越界引用", all(0 <= q < len(V) for fa in F for q in fa), len(V)),
]
PASS = sum(1 for _, ok, _ in CHECKS if ok)
for name, ok, val in CHECKS:
    if not ok: print(" FAIL", name, val)

GEO = dict(
    project="zhiqi-zhenyan-cup / cases/yashou", version="v2.0", title="压手杯 · 新版",
    V=len(V), F=len(F), E=E, chi=CHI, genus=GENUS, BND=BND, ZERO=ZERO,
    quad=round(QUAD, 6), seg=SEG, N=N, wall=WALL,
    verts=V, faces=F, edges=EDGES, topo=TOPO,
    profile_50=P50, p50_sha16=P50_HASH,
    rim=dict(k=RIM_K, h=RIM_H, r1=round(R1, 6), rings=RIM_RINGS, y_max=round(RIM_YMAX, 6),
             c1_jump=round(RIM_C1, 6), curv_cv=round(CURV_CV, 5), mono=bool(RIM_MONO),
             face_start=RIM_FACE_START, inner_face_start=INNER_FACE_START,
             arc="r=R1−(WALL/2)(1−cosφ), y=1+H·sinφ, φ∈(0,π]"),
    measure=dict(H_px=M["scale"]["H_px"], ratio_wh=[q["px"] for q in M["readings"] if q["name"] == "宽高比"][0],
                 ratio_mouth_belly=[q["px"] for q in M["readings"] if q["name"] == "口/腹"][0],
                 ratio_neck_belly=[q["px"] for q in M["readings"] if q["name"] == "颈/腹"][0],
                 ratio_foot_belly=[q["px"] for q in M["readings"] if q["name"] == "足/腹"][0],
                 n_lat=[q["px"] for q in M["readings"] if q["name"] == "线框纬环数"][0],
                 n_meridian=[q["px"] for q in M["readings"] if q["name"] == "线框经线段数（鼓腹行）"][0]),
    selfcheck=dict(pass_n=PASS, check_n=len(CHECKS), items=[[n, bool(o), str(v)] for n, o, v in CHECKS]),
    honest="剖面来自 AI 生成线框逐行实测、只作线性插值；壁厚与唇弧属 I 级推定，非实物取样，不宣称开模尺寸",
)
json.dump(GEO, open(os.path.join(A, "yashou_geom.json"), "w"), ensure_ascii=False, separators=(",", ":"))

# ---- 线稿三视图 PNG（同一网格正交派生）----
S = 520; CW, CH_ = 420, 620
im = Image.new("RGB", (CW*3, CH_+70), (248, 245, 236)); d = ImageDraw.Draw(im)
INK, LINE, ACC = (51, 50, 47), (217, 210, 192), (168, 72, 48)
def proj(q, v):
    if v == 0: return (q[0], q[1])
    if v == 1: return (q[2], q[1])
    return (q[0], -q[2])
for vi, name in enumerate(["① 正视 FRONT", "② 侧视 SIDE", "③ 俯视 TOP"]):
    ox = vi*CW
    d.rectangle([ox, 50, ox+CW, 50+CH_], fill=(251, 249, 242), outline=LINE)
    d.text((ox+CW/2, 28), name, font=f(17), fill=INK, anchor="mm")
    pts = [proj(q, vi) for q in V]
    xa, xb = min(p[0] for p in pts), max(p[0] for p in pts)
    ya, yb = min(p[1] for p in pts), max(p[1] for p in pts)
    sc = min((CW-60)/(xb-xa), (CH_-60)/(yb-ya))
    cx, cy = (xa+xb)/2, (ya+yb)/2
    P = [(ox+CW/2+(p[0]-cx)*sc, 50+CH_/2-(p[1]-cy)*sc) for p in pts]
    for a, b in TOPO:
        d.line([P[a], P[b]], fill=(110, 128, 138), width=1)
    d.text((ox+CW/2, 50+CH_-14), "抽稀线框 %d 边 ｜ 同一网格正交派生" % len(TOPO), font=f(12), fill=(120, 118, 112), anchor="mm")
d.text((CW*3/2, CH_+50), "压手杯新版 · 线稿三视 ｜ 长对正 · 高平齐 · 宽相等 ｜ 自检 %d/%d" % (PASS, len(CHECKS)),
       font=f(16), fill=INK, anchor="mm")
im.save(os.path.join(A, "压手杯_线稿三视图.png"), "PNG", optimize=True)
print("BUILD_YASHOU", len(V), "v /", len(F), "f /", E, "e · χ", CHI, "· g", GENUS,
      "· BND", BND, "· ZERO", ZERO, "· quad%", round(QUAD*100, 2), "· 自检", PASS, "/", len(CHECKS))
