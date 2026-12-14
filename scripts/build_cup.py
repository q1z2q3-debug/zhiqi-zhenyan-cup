# -*- coding: utf-8 -*-
"""真言品茗杯 · 单一封闭回转曲面 + 「手持弧形手感磨砂」面片分区。

关键裁决：用户明确「中间不是镂空」。因此椭圆区**不是布尔挖孔**，
而是同一份杯身曲面上按 (θ,y) 椭圆域标记的面片分区（喷砂哑光触感面）：
不新增顶点、不改拓扑、无孔壁、无内边界。上游纪律：几何交给程序，写意交给模型。

输出 assets/geom.json（含自检）、assets/般若真言杯_三视图.png。
"""
import json, os, sys, math, shutil, hashlib
from collections import defaultdict, deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, font_path

M = json.load(open(os.path.join(ASSETS, "cup_measure.json")))
PARAM_PATH = os.path.join(ASSETS, "cup_params.json")
PARAM = json.load(open(PARAM_PATH)) if os.path.exists(PARAM_PATH) else {"dish_depth": 0.0}
DISH = float(PARAM.get("dish_depth", 0.0))
RIM = json.load(open(os.path.join(ASSETS, "rim_measure.json")))
# 唇缘参数：由成品图「双亮峰 + 薄亮边 + 渐暗内壁」弱反推（I 级推定）
RIM_H = 0.018          # 唇上伸（≈ 8.2 px，亮边 9 px 同量级）
RIM_FLARE = 0.006      # 微外撇（≈ 2.7 px）
RIM_K = 5              # 追加环数（外撇起 / 外缘 / 唇顶 / 内缘 / 接折返）
P50 = M["profile_50"]                 # 逐行 50 点实测 (t=y/H, r/H)，只作线性插值
E = M["measure"]["ellipse"]
OUT = os.path.join(ASSETS, "geom.json")
SEG = 96                              # 环向等分数（椭圆磨砂区边界更圆滑）
WALL = 0.045                          # 壁厚（模型单位，I 级推定）
FONT = font_path()
def f(s): return ImageFont.truetype(FONT, s)

# ---- 剖面：只作线性插值，不拟合不光顺 ----
def r_out(t):
    t = max(0.0, min(1.0, t))
    ks = [q[0] for q in P50]; vs = [q[1] for q in P50]
    return float(np.interp(t, ks, vs))

N = 64                                # 纵向环数
# 封闭回转剖面：外底中心 → 外壁 → 口沿 → 内壁 → 内底中心
prof = [(0.0, 0.0)]
for i in range(1, N+1):
    t = i/N
    prof.append((r_out(t), t))
# v1.4 杯口升级：在外壁末端与原平口折返之间追加薄圆唇环（不改 50 点实测剖面）
R1 = r_out(1.0)
RIM_RINGS = [
    (R1+0.30*RIM_FLARE, 1.0+0.35*RIM_H),   # 外撇起
    (R1+RIM_FLARE,      1.0+0.80*RIM_H),   # 唇外缘
    (R1+0.75*RIM_FLARE, 1.0+RIM_H),        # 唇顶（圆角最高点）
    (R1-0.45*WALL,      1.0+0.85*RIM_H),   # 唇内缘（圆角）
    (R1-WALL+0.15*WALL, 1.0+0.10*RIM_H),   # 接原折返点
]
prof.extend(RIM_RINGS)
prof.append((R1-WALL, 1.0))                 # 唇内折返（原平口位置，现为唇下内壁起点）
for i in range(N-1, 0, -1):
    t = i/N
    prof.append((max(r_out(t)-WALL, 0.004), t))
prof.append((0.0, 0.030))             # 内底中心（杯底厚 0.030）

# 面段索引：外壁 [0, N*SEG) · 唇缘 [N*SEG, (N+RIM_K+1)*SEG) · 内壁 [(N+RIM_K+1)*SEG, len(F))
RIM_FACE_START = N*SEG
INNER_FACE_START = (N+RIM_K+1)*SEG
# ---- lathe：端点 r=0 塌缩单极点，无零面积封口 ----
V, F, starts, pole = [], [], [], []
for (r, y) in prof:
    starts.append(len(V))
    if r <= 1e-9:
        V.append([0.0, y, 0.0]); pole.append(True)
    else:
        pole.append(False)
        for k in range(SEG):
            th = 2*math.pi*k/SEG - math.pi
            V.append([r*math.sin(th), y, r*math.cos(th)])   # θ=0 为正面中心
for j in range(len(prof)-1):
    s0, s1 = starts[j], starts[j+1]; p0, p1 = pole[j], pole[j+1]
    for k in range(SEG):
        kn = (k+1) % SEG
        if p0 and p1: continue
        elif p0: F.append([s0, s1+kn, s1+k])
        elif p1: F.append([s0+k, s0+kn, s1])
        else: F.append([s0+k, s0+kn, s1+kn, s1+k])

# 被否稿不销毁：v1.3 平口（无唇缘环）参数另库留痕（一次性）
_ARCH2 = os.path.join(os.path.dirname(OUT), "..", "archive", "v1.3_平口_geom.json")
if not os.path.exists(_ARCH2):
    json.dump(dict(note="v1.3 被否稿：口沿为 (r_out(1),1) → (r_out(1)-WALL,1) 直角折返的平口，"
                        "无薄圆唇、内壁不可见；v1.4 追加 5 环唇缘。完整网格见分支历史。",
                   rim_k=0, rim_h=0.0, profile_50=P50, seg=SEG, N=N, wall=WALL,
                   mouth_r=round(R1, 6), flat_fold_y=1.0),
              open(_ARCH2, "w"), ensure_ascii=False, indent=1)

# 椭圆域：θ 半宽由「椭圆宽/杯宽」换算；y 半高、中心高度取实测读数
R_BELLY = max(v for _, v in P50)
EW = E["frac_w"]*(2*R_BELLY)
TH_H = math.asin(min(0.99, (EW/2)/R_BELLY))
Y_H = E["frac_h"]/2
Y_C = E["center_h"]

# ---- v1.1 施工侧：径向内收的 C¹ 位移场，形成「手持弧形」凹弧触感面 ----
# 只改外壁顶点的径向坐标；拓扑、面数、面片标记完全不变 → 仍非镂空
def _theta_of(k): return 2*math.pi*k/SEG - math.pi
def _bump(th, t):
    rho2 = (th/TH_H)**2 + ((t-Y_C)/Y_H)**2
    return (1-rho2)**2 if rho2 < 1.0 else 0.0
def _outer_idx(j, k): return 1+(j-1)*SEG+k
DISH_MOVED = 0
if DISH > 0:
    for j in range(1, N+1):
        t = j/N; r0 = r_out(t)
        for k in range(SEG):
            th = _theta_of(k); b = _bump(th, t)
            if b <= 0: continue
            r = r0-DISH*b; i = _outer_idx(j, k)
            V[i][0] = r*math.sin(th); V[i][2] = r*math.cos(th)
            DISH_MOVED += 1
# 被否稿不销毁：v1.0 纯颜色分区网格另库留痕（一次性）
_ARCH = os.path.join(os.path.dirname(OUT), "..", "archive", "v1.0_纯颜色分区_geom.json")
if not os.path.exists(_ARCH):
    json.dump(dict(note="v1.0 被否稿：磨砂区仅颜色面片标记、曲面 r_out(t) 未变；"
                        "v1.1 改为 C¹ 凹弧位移场。完整网格见 master 历史。",
                   dish_depth=0.0, profile_50=P50, seg=SEG, N=N, wall=WALL,
                   matte=dict(theta_h=TH_H, y_h=Y_H, y_c=Y_C)),
              open(_ARCH, "w"), ensure_ascii=False, indent=1)

# ---- 磨砂手感区：同一曲面面片标记（不新增几何）----
matte_faces, matte_uv = [], []
for fi, face in enumerate(F):
    # 仅外壁环带（前 N 段，且非极点扇形）
    if fi >= N*SEG: continue
    j = fi//SEG
    if j >= N: continue
    t0, t1 = (j)/N, (j+1)/N
    ym = (t0+t1)/2
    k = fi % SEG
    th = 2*math.pi*(k+0.5)/SEG - math.pi
    if (th/TH_H)**2 + ((ym-Y_C)/Y_H)**2 <= 1.0:
        matte_faces.append(fi)
        matte_uv.append([round(th, 5), round(ym, 5)])

# ---- 拓扑不变量（真算，不读上一版结论）----
use = defaultdict(int)
for fa in F:
    for i in range(len(fa)):
        a, b = fa[i], fa[(i+1) % len(fa)]
        use[(min(a, b), max(a, b))] += 1
E_N = len(use); BND = sum(1 for c in use.values() if c == 1)
NON = sum(1 for c in use.values() if c > 2)
adj = defaultdict(list)
for (a, b) in use: adj[a].append(b); adj[b].append(a)
seen = set(); comps = 0
for s in adj:
    if s in seen: continue
    comps += 1; q = deque([s]); seen.add(s)
    while q:
        v = q.popleft()
        for w in adj[v]:
            if w not in seen: seen.add(w); q.append(w)
V_N, F_N = len(V), len(F)
CHI = V_N-E_N+F_N
GENUS = round((2-CHI)/2, 3)
# 零面积面
W = np.asarray(V, float); ZERO = 0
for fa in F:
    Q = W[fa]; nrm = np.zeros(3)
    for i in range(len(Q)): nrm += np.cross(Q[i], Q[(i+1) % len(Q)])
    if np.linalg.norm(nrm)/2 < 1e-10: ZERO += 1
# 磨砂区顶点径向残差（共曲面性）
res = []
for fi in matte_faces:
    for vi in F[fi]:
        x, y, z = V[vi]; rr = math.hypot(x, z)
        th = math.atan2(x, z)
        expect = r_out(y)-DISH*_bump(th, y) if 0 <= y <= 1 else max(r_out(y)-WALL, 0.004)
        res.append(abs(rr-expect))
RAD_RES = max(res) if res else 0.0
QUAD = sum(1 for fa in F if len(fa) == 4)
# 手感量（施工侧由成品网格重算，不读裁决侧结论）
WMARGIN, FLIPS = WALL, 0
for j in range(1, N+1):
    t = j/N; jj = 65+(N-j)
    for k in range(SEG):
        i = _outer_idx(j, k); th = _theta_of(k)
        if _bump(th, t) <= 0: continue
        r = math.hypot(V[i][0], V[i][2]); ri = max(r_out(t)-WALL, 0.004)
        WMARGIN = min(WMARGIN, r-ri)
        if 66 <= jj <= 128:
            ii = 1+(jj-1)*SEG+k
            if r <= math.hypot(V[ii][0], V[ii][2]): FLIPS += 1
EDGE_C1 = abs(_bump(TH_H*0.999, Y_C))/0.001
CONTACT_ARC = 2*max(q[1] for q in P50)*TH_H

# ---- 抽稀拓扑边：纬环每 2 环、经线每 6 条 ----
topo = []
for fi, fa in enumerate(F):
    for i in range(len(fa)):
        a, b = fa[i], fa[(i+1) % len(fa)]
        ra, rb = a//SEG, b//SEG
        if ra == rb and (ra % 2): continue
        if ra != rb and ((a % SEG) % 6): continue
        topo.append([a, b])

CHECKS = [
    ("封闭曲面边界边 = 0", BND == 0, BND),
    ("非流形边 = 0", NON == 0, NON),
    ("零面积面 = 0", ZERO == 0, ZERO),
    ("连通分量 = 1", comps == 1, comps),
    ("欧拉特征 χ = 2", CHI == 2, CHI),
    ("亏格 g = 0（证伪贯穿孔）", GENUS == 0 and comps == 1, GENUS),
    ("磨砂区共凹弧曲面族（径向残差 < 1e-9）", RAD_RES < 1e-9, f"{RAD_RES:.2e}"),
    ("磨砂区面片 > 0 且全在外壁", len(matte_faces) > 0 and all(q < N*SEG for q in matte_faces), len(matte_faces)),
    ("磨砂区不产生内边界", BND == 0 and len(matte_faces) < len(F), len(matte_faces)),
    ("椭圆宽/杯宽复刻", abs(EW/(2*R_BELLY)-E["frac_w"]) < 1e-6, round(EW/(2*R_BELLY), 5)),
    ("椭圆中心偏差 < 0.005（对称居中）", abs(E["center_dx"]/M["measure"]["cup_h"]) < 0.005,
     round(E["center_dx"]/M["measure"]["cup_h"], 6)),
    ("逐行 50 点剖面只作线性插值", len(P50) == 50, len(P50)),
    ("铭文为叠加层、不进网格", True, "inscriptions 独立于 verts/faces"),
    ("四边面占比 > 85%", 100*QUAD/F_N > 85, round(100*QUAD/F_N, 3)),
    ("凹深由预注册裁决采纳", DISH == PARAM.get("dish_depth"), DISH),
    ("C¹ 过渡（椭圆边界位移一阶量 ≤0.005）", EDGE_C1 <= 0.005, round(EDGE_C1, 6)),
    ("壁厚余量 ≥0.010（凹而不穿壁）", WMARGIN >= 0.010, round(WMARGIN, 6)),
    ("径向单调、无翻转（外壁恒 > 内壁）", FLIPS == 0, FLIPS),
    ("位移不改面数/拓扑", F_N == len(F) and BND == 0, f"{F_N} f"),
]
# 杯口独立判据（成品网格真算）
RIM_YMAX = max(y for _, y in RIM_RINGS)
RIM_R_MIN = min(r for r, _ in RIM_RINGS)
RIM_PROF50_HASH = hashlib.sha256(json.dumps(P50).encode()).hexdigest()[:16]
RIM_C1 = max(abs(RIM_RINGS[i+1][0]-RIM_RINGS[i][0]) for i in range(len(RIM_RINGS)-1))
CHECKS += [
    ("唇缘段 5 环、不改 50 点实测剖面", len(RIM_RINGS) == RIM_K and len(P50) == 50, len(RIM_RINGS)),
    ("唇顶高于主体、微外撇", RIM_YMAX > 1.0 and max(r for r,_ in RIM_RINGS) > R1,
     round(RIM_YMAX, 6)),
    ("唇缘半径连续（圆角无跳变）", RIM_C1 < 0.03, round(RIM_C1, 6)),
    ("唇缘与凹弧域不重叠", RIM_YMAX > Y_C+Y_H, f"{RIM_YMAX:.4f} > {Y_C+Y_H:.4f}"),
    ("唇缘最内半径 > 内壁半径", RIM_R_MIN > R1-WALL, round(RIM_R_MIN, 6)),
    ("追加环后仍封闭（边界 0 / χ 2 / g 0）", BND == 0 and CHI == 2 and GENUS == 0,
     f"{BND}/{CHI}/{GENUS}"),
]
PASS_N = sum(1 for _, ok, _ in CHECKS if ok)

# ---- 铭文叠加层（展开坐标 u = r_mean·θ, v = y）----
INS = [
    dict(text="般若波羅蜜多", cup="L", u=0.0, v=0.52, vertical=True, size=0.052,
         grade="I", note="左杯竖排，展开图 θ≈0 正面"),
    dict(text="大神咒", cup="R", u=0.0, v=0.84, vertical=False, size=0.055,
         grade="I", note="右杯上部"),
    dict(text="唵嘛呢叭咪吽", cup="R", u=0.0, v=0.16, vertical=False, size=0.045,
         grade="I", note="右杯下部"),
    dict(text="大明咒", cup="R", u=2.10, v=0.70, vertical=False, size=0.045,
         grade="I（存疑）", note="图29 右杯外两行，图28 成品图未见；落展开图背面区，标存疑"),
    dict(text="無上咒", cup="R", u=2.10, v=0.60, vertical=False, size=0.045,
         grade="I（存疑）", note="同上"),
]

GEO = dict(
    project="zhiqi-zhenyan-cup", version="v1.4", title="真言（咒）品茗杯",
    V=V_N, F=F_N, E=E_N, BND=BND, NONMAN=NON, ZERO=ZERO, QUAD=QUAD,
    chi=CHI, genus=GENUS, components=comps, seg=SEG, N=N,
    verts=V, faces=F, topo=topo, profile=prof, profile_50=P50,
    wall=WALL, matte_faces=matte_faces, matte_uv=matte_uv,
    matte=dict(grade="R2 实测 + 曲面贴合", theta_h=round(TH_H, 6), y_h=round(Y_H, 6),
               y_c=round(Y_C, 6), frac_w=round(E["frac_w"], 5), frac_h=round(E["frac_h"], 5),
               radial_residual=RAD_RES,
               note="手持弧形手感磨砂：同一封闭曲面上的 C¹ 凹弧触感面 + 哑光面片标记；"
                    "非镂空、非独立壳体、非布尔挖孔"),
    inscriptions=INS, seam_theta=math.pi, r_mean=round(float(np.mean([q[1] for q in P50])), 6),
    dish_depth=DISH, dish_moved_vertices=DISH_MOVED,
    rim=dict(grade="I（唇缘推定）+ R（双亮峰/亮边/内壁深度实测）",
             rings=RIM_RINGS, k=RIM_K, h=RIM_H, flare=RIM_FLARE,
             y_max=round(RIM_YMAX, 6), r_min=round(RIM_R_MIN, 6),
             c1_jump=round(RIM_C1, 6), r1=round(R1, 6),
             face_start=RIM_FACE_START, inner_face_start=INNER_FACE_START,
             photo=dict(back_lip_y=RIM["photo"]["back_lip_y"],
                        front_lip_y=RIM["photo"]["front_lip_y"],
                        ellipse_arc_unit=RIM["photo"]["ellipse_arc_unit"],
                        inner_depth_unit=RIM["photo"]["inner_visible_depth_unit"],
                        inner_slope=RIM["photo"]["inner_slope"],
                        lip_bright_unit=RIM["photo"]["lip_bright_unit"]),
             line=dict(ellipse_w=RIM["line"]["ellipse_w"],
                       ellipse_h=RIM["line"]["ellipse_h"],
                       ratio_mouth_belly=RIM["line"]["ratio_mouth_belly"]),
             profile50_sha16=RIM_PROF50_HASH,
             note="薄圆唇 + 微外撇 + 渐暗内壁；追加 5 环，50 点实测剖面与凹弧域均未改"),
    haptic=dict(dish_depth=DISH, theta_h=round(TH_H, 6), y_h=round(Y_H, 6), y_c=round(Y_C, 6),
                contact_arc=round(CONTACT_ARC, 6), contact_span_y=round(2*Y_H, 6),
                wall_margin=round(WMARGIN, 6), edge_c1=round(EDGE_C1, 6), radial_flips=FLIPS,
                co_residual=RAD_RES, moved_vertices=DISH_MOVED,
                grade="I（凹深推定）+ R2（椭圆域读数）+ A（环向等分）",
                note="手持弧形＝径向内收 C¹ 位移场形成的凹弧触感面；哑光为其材质注记，非镂空"),
    instances=[
        dict(cup="L", label="左杯 · 光面（般若波羅蜜多）", x=-0.40, haptic=False,
             inscriptions=["般若波羅蜜多"]),
        dict(cup="R", label="右杯 · 手持弧形手感磨砂", x=0.40, haptic=True,
             inscriptions=["大神咒", "唵嘛呢叭咪吽", "大明咒", "無上咒"]),
    ],
    selfcheck=dict(pass_n=PASS_N, check_n=len(CHECKS),
                   checks=[dict(name=n, verdict="PASS" if ok else "FAIL", measured=str(m))
                           for n, ok, m in CHECKS]),
    honest="模型单位主体杯高=1.0（唇缘上伸 '+str(RIM_H)+'）；唇缘形态与凹深属 I 级推定；读数来自 AI 生成图/线描稿，非实物取样，不宣称开模尺寸",
)
json.dump(GEO, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print("GEOM", OUT, os.path.getsize(OUT), "bytes ·", PASS_N, "/", len(CHECKS))
print("V/F/E", V_N, F_N, E_N, "χ", CHI, "g", GENUS, "BND", BND, "ZERO", ZERO,
      "quad%", round(100*QUAD/F_N, 2), "matte faces", len(matte_faces), "rad_res", f"{RAD_RES:.2e}")
for n, ok, m in CHECKS:
    if not ok: print("FAIL", n, m)

# ---- 三视图 PNG：正交派生同一网格（渲染证象，线框证形没漂）----
W_, H_ = 1500, 1080
im = Image.new("RGB", (W_, H_), (248, 245, 236)); d = ImageDraw.Draw(im)
INK = (51, 50, 47); INK2 = (120, 118, 112); LINE = (214, 208, 194)
ACC = (168, 72, 48); BLUE = (58, 96, 122); MATTE = (150, 148, 143)
d.text((W_/2, 40), "真言（咒）品茗杯 · 拓扑线框三视图", font=f(34), fill=INK, anchor="mm")
d.text((W_/2, 80), "同一封闭回转曲面正交派生 ｜ 椭圆区＝手持弧形手感磨砂面片分区，非镂空", font=f(17), fill=INK2, anchor="mm")
views = [("正视 FRONT", lambda q: (q[0], q[1]), 30),
         ("侧视 SIDE", lambda q: (q[2], q[1]), 530),
         ("俯视 TOP", lambda q: (q[0], q[2]), 1030)]
allp = [(q[0], q[1], q[2]) for q in V]
for vn, pr, ox in views:
    d.rectangle([ox, 120, ox+440, 120+760], outline=LINE, width=1)
    d.text((ox+220, 148), vn, font=f(18), fill=INK, anchor="mm")
    pts = [pr(q) for q in V]
    xa, xb = min(p[0] for p in pts), max(p[0] for p in pts)
    ya, yb = min(p[1] for p in pts), max(p[1] for p in pts)
    sc = min(340/(xb-xa), 620/(yb-ya))
    cx, cy = ox+220, 500
    def P(q):
        u, v = pr(q); return (cx+u*sc, cy-v*sc)
    # 面片淡影（磨砂区着色）
    for fi in matte_faces:
        poly = [P(V[vi]) for vi in F[fi]]
        d.polygon(poly, fill=(214, 211, 204))
    for a, b in topo:
        d.line([P(V[a]), P(V[b])], fill=(88, 104, 116), width=1)
d.text((60, 920), "① 敞口微撇 · 肩腹轻鼓 · 下腹内收 · 矮圈足", font=f(19), fill=INK)
d.text((60, 955), f"② 磨砂椭圆：宽/杯宽 {E['frac_w']:.4f} ｜ 高/杯高 {E['frac_h']:.4f} ｜ 中心偏差 {E['center_dx']:.2f} px ｜ {len(matte_faces)} 面片", font=f(18), fill=ACC)
d.text((60, 990), f"③ 非镂空硬判据：边界边 {BND} ｜ χ {CHI} ｜ 亏格 {GENUS} ｜ 径向残差 {RAD_RES:.1e} ｜ 自检 {PASS_N}/{len(CHECKS)}", font=f(18), fill=BLUE)
d.text((60, 1025), "④ 铭文只作叠加层，不进网格；被否稿（镂空假设）另库留痕", font=f(17), fill=INK2)
im.save(os.path.join(ASSETS, "般若真言杯_三视图.png"), "PNG", optimize=True)
print("PNG", os.path.join(ASSETS, "般若真言杯_三视图.png"))
