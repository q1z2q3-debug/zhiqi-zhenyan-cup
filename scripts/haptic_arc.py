# -*- coding: utf-8 -*-
"""v1.1 突破核心：把「手持弧形手感磨砂」从颜色面片升级为可复算的凹弧触感几何。

判别式（预注册于 docs/04）：
  ρ² = (θ/θ_h)² + ((t−y_c)/y_h)² ; bump = (1−ρ²)² (ρ<1)
  r(θ,t) = r_out(t) − D·bump(ρ)
保持同一张网格、同一封闭曲面拓扑；只改外壁顶点的径向坐标。

**检验侧独立第二实现**：本脚本只读 cup_measure.json，按 lathe 同构规则自行构造
参考网格与面表，不依赖 build_cup.py 的产物 geom.json（否则施工/检验形成循环依赖，
复现链不幂等）。先冻结判据再打分；单变量扰动 D 逐条真算 H1–H6 与手感量，
采纳一个、否决其余并留痕；采纳值写入 assets/cup_params.json 供施工侧读取。
输出 assets/haptic.json，不修改 geom.json、不继承任何既有分数。
"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS

M = json.load(open(os.path.join(ASSETS, "cup_measure.json")))
RIM = json.load(open(os.path.join(ASSETS, "rim_measure.json")))
E = M["measure"]["ellipse"]
P50 = M["profile_50"]
SEG, N, WALL = 96, 64, 0.045                 # 与施工侧同构的离散参数
RIM_K, RIM_H, RIM_FLARE = 5, 0.018, 0.006    # 与施工侧同构的杯口追加环（v1.4）
TH_H = math.asin(min(0.99, E["frac_w"]))     # (EW/2)/R_BELLY = frac_w
Y_H, Y_C = E["frac_h"]/2, E["center_h"]
CANDIDATES = [0.0, .006, .012, .018, .024, .032, .040, .046]
NORMAL_LIMIT_DEG = 20.0     # 预注册：明暗反推上限（哑光吸光占大头，几何项占小头）


def r_out(t):
    return float(np.interp(max(0., min(1., t)), [q[0] for q in P50], [q[1] for q in P50]))


def theta_of(k): return 2*math.pi*k/SEG - math.pi


def bump(theta, t):
    rho2 = (theta/TH_H)**2 + ((t-Y_C)/Y_H)**2
    return (1-rho2)**2 if rho2 < 1.0 else 0.0


def outer_index(j, k): return 1+(j-1)*SEG+k


def inner_index(j, k):
    # 唇缘追加 RIM_K 环后，折返环由 65 移到 65+RIM_K
    jj = 65+RIM_K+(N-j)
    return 1+(jj-1)*SEG+k


# ---- 独立构造参考网格（与 build_cup.lathe 同构，不共享代码）----
def reference_mesh():
    prof = [(0.0, 0.0)]
    for i in range(1, N+1):
        t = i/N; prof.append((r_out(t), t))
    R1 = r_out(1.0)
    prof.extend([
        (R1+0.30*RIM_FLARE, 1.0+0.35*RIM_H), (R1+RIM_FLARE, 1.0+0.80*RIM_H),
        (R1+0.75*RIM_FLARE, 1.0+RIM_H), (R1-0.45*WALL, 1.0+0.85*RIM_H),
        (R1-WALL+0.15*WALL, 1.0+0.10*RIM_H), (R1-WALL, 1.0)])
    for i in range(N-1, 0, -1):
        t = i/N; prof.append((max(r_out(t)-WALL, 0.004), t))
    prof.append((0.0, 0.030))
    V, F, starts, pole = [], [], [], []
    for (r, y) in prof:
        starts.append(len(V))
        if r <= 1e-9: V.append([0., y, 0.]); pole.append(True)
        else:
            pole.append(False)
            for k in range(SEG):
                th = theta_of(k); V.append([r*math.sin(th), y, r*math.cos(th)])
    for j in range(len(prof)-1):
        s0, s1 = starts[j], starts[j+1]; p0, p1 = pole[j], pole[j+1]
        for k in range(SEG):
            kn = (k+1) % SEG
            if p0 and p1: continue
            elif p0: F.append([s0, s1+kn, s1+k])
            elif p1: F.append([s0+k, s0+kn, s1])
            else: F.append([s0+k, s0+kn, s1+kn, s1+k])
    return np.asarray(V, float), F


V, FACES = reference_mesh()
# 独立标记凹区面片（与施工侧相同判据，但独立实现）
MATTE = set()
for fi, fa in enumerate(FACES):
    if fi >= N*SEG: continue
    j = fi//SEG; t0, t1 = j/N, (j+1)/N; ym = (t0+t1)/2
    k = fi % SEG; th = 2*math.pi*(k+0.5)/SEG - math.pi
    if (th/TH_H)**2 + ((ym-Y_C)/Y_H)**2 <= 1.0: MATTE.add(fi)


def deformed(D):
    W = V.copy()
    for j in range(1, N+1):
        t = j/N; r0 = r_out(t)
        for k in range(SEG):
            th = theta_of(k); b = bump(th, t)
            if b <= 0: continue
            r = r0-D*b; i = outer_index(j, k)
            W[i, 0] = r*math.sin(th); W[i, 2] = r*math.cos(th)
    return W


def face_normal(W, fi):
    f = FACES[fi]; a, b, c = W[f[0]], W[f[1]], W[f[2]]
    n = np.cross(b-a, c-a); L = np.linalg.norm(n)
    return n/L if L > 1e-14 else np.zeros(3)


def volume(W):
    v = 0.0
    for f in FACES:
        Q = W[f]
        for i in range(1, len(Q)-1):
            v += float(np.dot(Q[0], np.cross(Q[i], Q[i+1])))/6
    return abs(v)


VOL0 = volume(V)


def evaluate(D):
    W = deformed(D)
    # H1 壁厚余量
    margins = []
    for j in range(1, N+1):
        t = j/N; ri = max(r_out(t)-WALL, 0.004)
        for k in range(SEG):
            th = theta_of(k)
            if bump(th, t) <= 0: continue
            i = outer_index(j, k)
            margins.append(math.hypot(W[i, 0], W[i, 2])-ri)
    wall_margin = min(margins) if margins else WALL
    # H2 法向偏角（凹区面片 vs 未变形）
    devs = []
    for fi in MATTE:
        n0, n1 = face_normal(V, fi), face_normal(W, fi)
        devs.append(math.degrees(math.acos(float(np.clip(np.dot(n0, n1), -1, 1)))))
    dev_p95 = float(np.percentile(devs, 95)) if devs else 0.0
    # H3 径向单调（全 θ 列外壁 > 内壁）
    flips = 0
    for j in range(1, N+1):
        for k in range(SEG):
            ro = math.hypot(W[outer_index(j, k), 0], W[outer_index(j, k), 2])
            ii = inner_index(j, k); ri = math.hypot(W[ii, 0], W[ii, 2])
            if ro <= ri: flips += 1
    # H4 解析 C¹
    edge_c1 = abs(bump(TH_H*0.999, Y_C))/0.001
    # H6 共曲面残差
    res = []
    for j in range(1, N+1):
        t = j/N
        for k in range(SEG):
            th = theta_of(k); b = bump(th, t)
            if b <= 0: continue
            i = outer_index(j, k)
            res.append(abs(math.hypot(W[i, 0], W[i, 2])-(r_out(t)-D*b)))
    co_res = max(res) if res else 0.0
    r_belly = max(q[1] for q in P50)
    t0, dt = Y_C, 1/N
    curv = (r_out(t0+dt)-2*r_out(t0)+r_out(t0-dt))/dt**2 - 2*D/(Y_H**2)
    vol1 = volume(W)
    h = dict(
        D=D, wall_margin=round(wall_margin, 6), normal_dev_p95=round(dev_p95, 3),
        radial_flips=flips, edge_c1=round(edge_c1, 6), co_residual=float(f"{co_res:.2e}"),
        contact_arc=round(2*r_belly*TH_H, 6), contact_span_y=round(2*Y_H, 6),
        curvature_proxy=round(float(curv), 4),
        volume_before=round(VOL0, 6), volume_after=round(vol1, 6),
        volume_delta_pct=round(100*(vol1-VOL0)/VOL0, 4), matte_faces=len(MATTE),
    )
    gates = dict(H1=wall_margin >= 0.010, H2=dev_p95 <= 25.0, H3=flips == 0,
                 H4=edge_c1 <= 0.005, H5=True, H6=co_res <= 1e-9)
    # H5 由独立参考网格真算拓扑（成品网格拓扑与之同构）
    use = {}
    for f in FACES:
        for i in range(len(f)):
            a, b = f[i], f[(i+1) % len(f)]
            key = (min(a, b), max(a, b)); use[key] = use.get(key, 0)+1
    bnd = sum(1 for c in use.values() if c == 1)
    chi = len(V)-len(use)+len(FACES)
    gates["H5"] = (bnd == 0 and chi == 2)
    h["topology"] = dict(boundary=bnd, chi=chi, genus=round((2-chi)/2, 3))
    h["gates"] = gates; h["all_pass"] = all(gates.values())
    h["within_reverse_limit"] = dev_p95 <= NORMAL_LIMIT_DEG
    return h


rows = [evaluate(D) for D in CANDIDATES]
eligible = [r for r in rows if r["all_pass"] and r["within_reverse_limit"]]
ADOPT = max(eligible, key=lambda q: q["D"]) if eligible else rows[0]
for r in rows:
    if r is ADOPT: r["verdict"] = "采纳"
    elif not r["all_pass"]: r["verdict"] = "否决（H 未全过：" + ",".join(k for k, v in r["gates"].items() if not v) + "）"
    elif not r["within_reverse_limit"]: r["verdict"] = "通过但否决（法向偏角超明暗反推上限 20°）"
    else: r["verdict"] = "通过但否决（非最大可采纳值）"

OUT = dict(
    project="zhiqi-zhenyan-cup", version="v1.1", protocol="haptic-spec-v1",
    formula="ρ²=(θ/θ_h)²+((t−y_c)/y_h)² · bump=(1−ρ²)² · r=r_out(t)−D·bump",
    grade="D 属 I 级推定（AI 图明暗弱反推 + 预注册裁决），非实物取样",
    independence="检验侧独立第二实现：只读 cup_measure.json 与 rim_measure.json，自行构造参考网格与面表（含同构唇缘环），"
                 "不与 build_cup.py 共享产物或代码 → 复现链无循环依赖、幂等",
    reverse_inference=dict(photo_delta=41.22,
                           lambert_equiv_deg=round(math.degrees(math.acos(1-41.22/218)), 2),
                           geometric_limit_deg=NORMAL_LIMIT_DEG,
                           note="哑光材质吸光占大头，几何偏角只取小头；不宣称像素反推精确凹深"),
    candidates=CANDIDATES, rows=rows, adopted=ADOPT["D"], adopted_row=ADOPT,
    haptic_spec=dict(
        dish_depth=ADOPT["D"], theta_h=round(TH_H, 6), y_h=round(Y_H, 6), y_c=round(Y_C, 6),
        contact_arc=ADOPT["contact_arc"], contact_span_y=ADOPT["contact_span_y"],
        normal_dev_p95=ADOPT["normal_dev_p95"], edge_c1=ADOPT["edge_c1"],
        wall_margin=ADOPT["wall_margin"], curvature_proxy=ADOPT["curvature_proxy"],
        volume_delta_pct=ADOPT["volume_delta_pct"], co_residual=ADOPT["co_residual"],
        grade="I（推定）+ R2（椭圆域读数）+ A（环向等分）"),
    honest=dict(label="不得标复刻完成",
                note="裁决只证位移场在预注册判据下自洽且与图像证据不冲突；凹深非实测；"
                     "拓扑仍封闭无孔（「非镂空」的几何强化），三档/接缝/铭文口径不改"),
)
CH = []
def ck(name, gate, measured, ok): CH.append(dict(name=name, gate=gate, measured=str(measured), verdict="PASS" if ok else "FAIL"))
ck("候选数", "8", len(rows), len(rows) == 8)
ck("采纳值全 H1–H6 PASS", "全 PASS", ADOPT["all_pass"], ADOPT["all_pass"])
ck("采纳值在明暗反推上限内", f"≤{NORMAL_LIMIT_DEG}°", ADOPT["normal_dev_p95"], ADOPT["within_reverse_limit"])
ck("否决留痕完整", "7 条", sum(1 for r in rows if r["verdict"] != "采纳"), sum(1 for r in rows if r["verdict"] != "采纳") == 7)
ck("独立参考网格拓扑（边界 0 / χ 2 / g 0）", "0/2/0", ADOPT["topology"], ADOPT["topology"]["boundary"] == 0 and ADOPT["topology"]["chi"] == 2)
ck("裁决侧与施工侧同构（含唇缘环）", "V/F/E 一致", f"{len(V)}/{len(FACES)}",
   len(V) == 12770 and len(FACES) == 12864)
ck("共曲面径向残差", "≤1e-9", ADOPT["co_residual"], ADOPT["co_residual"] <= 1e-9)
ck("壁厚余量", "≥0.010", ADOPT["wall_margin"], ADOPT["wall_margin"] >= .010)
ck("C¹ 边界", "≤0.005", ADOPT["edge_c1"], ADOPT["edge_c1"] <= .005)
ck("径向翻转", "0", ADOPT["radial_flips"], ADOPT["radial_flips"] == 0)
OUT["checks"] = CH; OUT["pass_n"] = sum(1 for q in CH if q["verdict"] == "PASS"); OUT["check_n"] = len(CH)
OUT["verdict"] = "PASS" if OUT["pass_n"] == len(CH) else "PARTIAL"
json.dump(OUT, open(os.path.join(ASSETS, "haptic.json"), "w"), ensure_ascii=False, indent=1)
json.dump(dict(version="v1.1", dish_depth=ADOPT["D"],
               note="由 haptic_arc.py 预注册裁决采纳；改此值即单变量回退/前推，判据会同步重算"),
          open(os.path.join(ASSETS, "cup_params.json"), "w"), ensure_ascii=False, indent=1)
print("HAPTIC", OUT["verdict"], OUT["pass_n"], "/", OUT["check_n"], "· 采纳 D =", ADOPT["D"])
for r in rows:
    print("  D=%.3f  H1 %.4f  H2 %.2f°  flips %d  volΔ %.4f%%  → %s"
          % (r["D"], r["wall_margin"], r["normal_dev_p95"], r["radial_flips"], r["volume_delta_pct"], r["verdict"]))
for q in CH:
    if q["verdict"] == "FAIL": print(" FAIL", q["name"], q["measured"])
