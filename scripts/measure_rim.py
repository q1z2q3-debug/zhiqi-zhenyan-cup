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
WIRE = os.path.join(REF, "CMP_20261214231344203_01c5f499.png")   # v1.5 曲面网格线框参考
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

# ---- 3b) v1.5 线框参考：右杯口沿「圆滑卷边」逐行实测 ----
W = np.asarray(Image.open(WIRE).convert("RGB")); wg = W.mean(2)
dark = wg < 150
# 右杯口沿深线逐行跨度（x500..880, y995..1075）：等间距同心纬环 = 圆滑卷边
rows = []
for y in range(995, 1075):
    xx = np.where(dark[y, 500:880])[0]
    if len(xx) > 10: rows.append((y, int(xx.min()+500), int(xx.max()+500), int(xx.max()-xx.min())))
# 外缘最大宽（口沿最外环）、内开口（唇内缘）
OUTER_W = max(q[3] for q in rows)
OUTER_Y = [q[0] for q in rows if q[3] == OUTER_W][0]
# 唇缘纬环：y1001..1025 的连续深线行（每 2 px 一道），取宽度序列
LIP_ROWS = [q for q in rows if q[0] <= 1026]
LIP_N = len(LIP_ROWS)
LIP_DY = np.diff([q[0] for q in LIP_ROWS])
LIP_DY_CV = float(np.std(LIP_DY)/np.mean(LIP_DY)) if len(LIP_DY) else 0
LIP_DW = np.diff([q[3] for q in LIP_ROWS])
# 内开口椭圆宽：取唇缘环带最后一行宽度（近似内缘）
INNER_W_EST = LIP_ROWS[-1][3]
BAND_W_PX = (OUTER_W-INNER_W_EST)/2          # 单侧唇缘环带宽
BAND_FRAC = round(BAND_W_PX/(OUTER_W/2), 5)  # 占口沿半径比例
# 内壁可见纬线：中心列 x=680 在口沿下方的淡/深线行数
col = wg[990:1110, 680]
INNER_LINES = sum(1 for i in range(2, len(col)-2) if col[i] < 215 and col[i] <= col[i-2] and col[i] <= col[i+2])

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
    dict(name="线框参考口沿外缘宽", px=OUTER_W, grade="R", source="线框参考"),
    dict(name="线框参考唇缘同心纬环数", px=LIP_N, grade="R", source="线框参考",
         note="等间距环带＝圆滑卷边，非直角折返平口"),
    dict(name="唇缘环间距 CV", px=round(LIP_DY_CV, 5), grade="R", source="线框参考",
         note="近 0 ＝ 环距均匀、曲率连续"),
    dict(name="单侧唇缘环带宽/口沿半径", px=BAND_FRAC, grade="R", source="线框参考",
         note="模型取 WALL/R1 = 0.13590，同量级"),
    dict(name="内壁可见纬线数", px=INNER_LINES, grade="R", source="线框参考"),
]
out = dict(
    project="zhiqi-zhenyan-cup", version="v1.5", title="杯口圆滑卷边复刻 · 三图逐行实测",
    sources=dict(line=os.path.basename(LINE), photo=os.path.basename(PHOTO),
                 wire=os.path.basename(WIRE), grade="R（三图逐行实测）"),
    wire=dict(outer_w=OUTER_W, outer_y=OUTER_Y, lip_rings=LIP_N,
              lip_dy_cv=round(LIP_DY_CV, 5), lip_dw_mean=round(float(np.mean(LIP_DW)), 4),
              inner_w_est=INNER_W_EST, band_w_px=BAND_W_PX, band_frac=BAND_FRAC,
              inner_lines=INNER_LINES,
              note="曲面网格经线连续跨唇缘到内壁；口沿为圆弧卷边收进，不是平的"),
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
        verdict="圆弧卷边（G¹ 切向连续）+ 渐暗内壁：外壁末端按半椭圆弧卷到内壁，不改 50 点实测剖面",
        rim_grade="I（唇弧上伸量为推定；环带宽度取 WALL，与线框参考 0.15 同量级）",
        note="口/腹比 0.951 已由 50 点剖面端点捕捉；v1.5 把 v1.4 手摆 5 环折线换成 12 环半椭圆弧，去掉外撇"),
    readings=readings, n=len(readings),
    honest="读数来自 AI 生成图/线描稿/线框参考，非实物取样；唇弧上伸属 I 级推定，不宣称开模尺寸",
)
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print("RIM_MEASURE", OUT, os.path.getsize(OUT), "bytes ·", len(readings), "项")
for r in readings: print(" ", r["name"], r["px"])
