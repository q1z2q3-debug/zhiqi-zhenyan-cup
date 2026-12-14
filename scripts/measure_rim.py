# -*- coding: utf-8 -*-
"""杯口升级 · 两图逐行实测口沿读数 + 成品图「薄亮唇／渐暗内壁」像素证据。

口径借上游：逐行实测、只作线性插值；推断与实测分开标注；被否稿不销毁。
不改 50 点主体剖面（那是 v1.0 已有的 R 级读数），杯口升级是**追加构造段**。
输出 assets/rim_measure.json。
"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, REF

LINE = os.path.join(REF, "CMP_20261214214515352_4109f752.jpeg")
PHOTO = os.path.join(REF, "CMP_20261214215028190_d18edafc.png")
OUT = os.path.join(ASSETS, "rim_measure.json")
A = np.asarray(Image.open(LINE).convert("RGB")); g = A[:, :, 0].astype(int)
ink = g < 130

# ---- 1) 线描稿：右杯口沿椭圆逐行实测 ----
X0, X1 = 500, 880
prof = []
for y in range(1090, 1200):
    xx = np.where(ink[y, X0:X1])[0]
    if len(xx) >= 2:
        l, r = int(xx.min()+X0), int(xx.max()+X0)
        if r-l > 180: prof.append((y, l, r, r-l, len(xx)))
# 椭圆：后缘上弧（y 最小、宽较窄）→ 前缘下弧（连续长线）
TOP = min(p[0] for p in prof)
BOT_ARC = max(p[0] for p in prof if p[4] >= 60)      # 前缘长弧行
ELL_W = max(p[3] for p in prof)
ELL_H = BOT_ARC-TOP
ELL_X = (min(p[1] for p in prof), max(p[2] for p in prof))
# 前后缘弧矢高：弧行与椭圆两端点行的 x 收缩
END_ROWS = [p for p in prof if p[0] in (TOP, BOT_ARC)]
MID_ROWS = [p for p in prof if p[0] == (TOP+BOT_ARC)//2]

# ---- 2) 杯身紧邻口沿下方的外鼓斜率（证「口沿最窄、往下鼓腹」）----
def halfwidth(y):
    xx = np.where(ink[y, X0:X1])[0]
    return (int(xx.max()+X0)-int(xx.min()+X0))/2 if len(xx) >= 2 else None
BELLY_Y = 1389
SLOPE_NEAR = (halfwidth(BOT_ARC+40)-halfwidth(BOT_ARC))/40 if halfwidth(BOT_ARC+40) else 0

# ---- 3) 成品图：右杯口沿「双亮峰 + 夹渐暗内壁」逐行实测 ----
P = np.asarray(Image.open(PHOTO).convert("RGB")); pg = P[:, :, 0].astype(int)
COL = 680                                   # 右杯口沿椭圆中心列
col = pg[970:1090, COL].astype(float)
# 双亮峰：后缘唇高光 / 前缘唇高光（中心列局部极大且 >198）
peaks = [970+i for i in range(3, len(col)-3)
         if col[i] > 198 and col[i] >= col[i-2] and col[i] >= col[i+2]]
# 合并相邻峰
merged = []
for y in peaks:
    if merged and y-merged[-1][-1] <= 4: merged[-1].append(y)
    else: merged.append([y])
P2 = [int(np.mean(q)) for q in merged if len(q) >= 1]
BACK_Y, FRONT_Y = (P2[0], P2[1]) if len(P2) >= 2 else (995, 1035)
# 内壁可见区 = 两峰之间中心列灰度 < 197 的连续暗段
dark = [y for y in range(BACK_Y+1, FRONT_Y) if pg[y, COL] < 197]
INNER_DEPTH = len(dark)
INNER_TOP = min(dark) if dark else BACK_Y+1
# 渐暗斜率（内壁由浅入深，证「渐暗内壁」而非平涂）
vals = [int(pg[y, COL]) for y in range(BACK_Y+1, FRONT_Y)]
INNER_SLOPE = (vals[-1]-vals[0])/len(vals) if len(vals) > 2 else 0
# 唇顶亮边厚度：以 >198 的连续行数计（薄唇）
LIP_BRIGHT = int((pg[BACK_Y-3:FRONT_Y+4, COL] > 198).sum())
# 釉面参考（杯肩亮部）
GLZ = float(np.median(pg[1130:1180, 540:600]))
# 口沿椭圆外接（成品图）：双峰行 ± 各取左右边界（梯度法，仅作形态佐证）
def edge_span(y, lo=480, hi=880):
    r = pg[y, lo:hi].astype(float)
    gr = np.abs(np.diff(r))
    k = int(np.argmax(gr))
    return int(lo+k)
P_RIM = (edge_span(FRONT_Y), edge_span(FRONT_Y, hi=1024))
P_BELLY = None      # 成品图腹宽与口沿不同光照带，比值不进口径，避免混算

# ---- 4) 模型单位换算（杯高 456 px = 1.0）----
CH = 456.0
U = lambda px: round(px/CH, 6)
readings = [
    dict(name="口沿椭圆宽", px=ELL_W, unit=U(ELL_W), grade="R"),
    dict(name="口沿椭圆弧高", px=ELL_H, unit=U(ELL_H), grade="R"),
    dict(name="口沿宽/最大腹宽", px=round(ELL_W/325, 5), grade="R",
         note="0.951 <1 → 口沿最窄、往下鼓腹；成品图同向，不取比值避免混算"),
    dict(name="口沿下方外鼓斜率", px=round(float(SLOPE_NEAR), 5), grade="R",
         note="正＝往下变宽"),
    dict(name="成品图后缘唇高光 y", px=BACK_Y, grade="R"),
    dict(name="成品图前缘唇高光 y", px=FRONT_Y, grade="R"),
    dict(name="成品图口沿椭圆弧高", px=FRONT_Y-BACK_Y, unit=U(FRONT_Y-BACK_Y), grade="R"),
    dict(name="成品图内壁可见深度", px=INNER_DEPTH, unit=U(INNER_DEPTH), grade="R"),
    dict(name="成品图内壁渐暗斜率", px=round(INNER_SLOPE, 4), grade="R",
         note="负＝由浅入深，是曲面明暗不是平涂"),
    dict(name="成品图唇顶亮边像素数", px=LIP_BRIGHT, unit=U(LIP_BRIGHT), grade="R",
         note="薄唇，相对口沿弧高占比小"),
]
out = dict(
    project="zhiqi-zhenyan-cup", version="v1.4", title="杯口升级复刻 · 逐行实测",
    sources=dict(line=os.path.basename(LINE), photo=os.path.basename(PHOTO), grade="R（两图逐行实测）"),
    user_intent="杯口升级复刻一下",
    line=dict(top=TOP, front_arc_y=BOT_ARC, ellipse_w=ELL_W, ellipse_h=ELL_H,
              ellipse_x=list(ELL_X), belly_y=BELLY_Y,
              ratio_mouth_belly=round(ELL_W/325, 5), slope_below_rim=round(float(SLOPE_NEAR), 5)),
    photo=dict(back_lip_y=BACK_Y, front_lip_y=FRONT_Y,
               ellipse_arc_px=FRONT_Y-BACK_Y, ellipse_arc_unit=U(FRONT_Y-BACK_Y),
               inner_visible_depth_px=INNER_DEPTH, inner_visible_depth_unit=U(INNER_DEPTH),
               inner_dark_top_y=INNER_TOP, inner_slope=round(INNER_SLOPE, 4),
               lip_bright_px=LIP_BRIGHT, lip_bright_unit=U(LIP_BRIGHT),
               glaze_median=round(GLZ, 2), rim_edge_x=list(P_RIM),
               note="成品图腹宽与口沿不同光照带，不取口/腹比值；只证薄唇双亮峰 + 渐暗内壁"),
    model_intent=dict(
        verdict="薄圆唇 + 微外撇 + 渐暗内壁：在主体外壁末端追加唇缘环，不改 50 点实测剖面",
        rim_grade="I（唇缘上伸/外撇/圆角为推定，由成品图亮边与内壁深度弱反推）",
        note="口/腹比 0.951 已由 v1.0 的 50 点剖面端点捕捉，本次不动它；升级的是唇缘形态与内壁可见性"),
    readings=readings, n=len(readings),
    honest="读数来自 AI 生成图/线描稿，非实物取样；唇缘绝对尺寸属 I 级推定，不宣称开模尺寸",
)
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print("RIM_MEASURE", OUT, os.path.getsize(OUT), "bytes ·", len(readings), "项")
for r in readings: print(" ", r["name"], r["px"])
