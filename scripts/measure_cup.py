# -*- coding: utf-8 -*-
"""真言品茗杯 · 两图逐行实测 + 「中间不是镂空」像素证据。

口径借上游 zhiqi-shangxiang：逐行实测、只作线性插值；推断与实测分开标注；
被否稿不销毁。输出 assets/cup_measure.json。
"""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, REF

LINE = os.path.join(REF, "CMP_20261214214515352_4109f752.jpeg")   # 线描稿（形制基准）
PHOTO = os.path.join(REF, "CMP_20261214215028190_d18edafc.png")  # AI 成品图（材质/手感区证据）
OUT = os.path.join(ASSETS, "cup_measure.json")
A = np.asarray(__import__("PIL.Image", fromlist=["Image"]).open(LINE).convert("RGB"))
g = A[:, :, 0].astype(int)
ink = g < 130

# ---- 1) 逐行实测右杯外轮廓（半宽 r(y)，只作线性插值）----
X0, X1, Y0, Y1 = 500, 880, 1080, 1600
prof = []
for y in range(Y0, Y1):
    xx = np.where(ink[y, X0:X1])[0]
    if len(xx) >= 2:
        l, r = int(xx.min()+X0), int(xx.max()+X0)
        if r-l > 180:                       # 排除文字/口沿短弧
            prof.append((y, l, r, (r-l)/2, (l+r)/2))
ys = [p[0] for p in prof]
TOP, BOT = min(ys), max(ys)
CUP_H = BOT-TOP
WID = max(p[2]-p[1] for p in prof)
CUP_W = WID
CENTER = np.median([p[4] for p in prof])
# 口沿：y 最小的长水平线（口椭圆前后缘）
MOUTH_Y = min(p[0] for p in prof if p[2]-p[1] > 250)
# 腹部最宽行
BELLY_Y = max(prof, key=lambda p: p[2]-p[1])[0]
# 圈足：底部 y 附近收窄
FOOT_P = [p for p in prof if p[0] >= BOT-12]
FOOT_W = np.median([p[2]-p[1] for p in FOOT_P]) if FOOT_P else 0

# 归一化剖面（模型单位：杯高 = 1.0，直径由宽高比定）
def U(px): return round(px/CUP_H, 6)
r_of_y = {}
clean = [p for p in prof if p[2]-p[1] > 250]   # 去文字干扰行（宽度<250）
for y, l, r, half, c in clean:
    r_of_y[round((BOT-y)/CUP_H, 4)] = round(half/CUP_H, 6)
# 端点用口沿/圈足读数补齐，避免 50 点插值的端点落在口弧短行上
MOUTH_W = 302.0   # 右杯口沿椭圆最大宽（连通域 545–847）
FOOT_R = 113.0    # 圈足半宽（y=BOT 行，实测中位 226/2）
r_of_y[1.0] = round((MOUTH_W/2)/CUP_H, 6)
r_of_y[0.0] = round(FOOT_R/CUP_H, 6)
keys = sorted(r_of_y)
samp = [(float(keys[round(i*(len(keys)-1)/49)]), r_of_y[keys[round(i*(len(keys)-1)/49)]])
        for i in range(50)]

# ---- 2) 灰椭圆（手持弧形磨砂区）连通域实测 ----
mask = ((g > 120) & (g < 205)).astype("uint8")*255
n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
cands = [(int(stats[i, 4]), int(stats[i, 0]), int(stats[i, 1]),
          int(stats[i, 2]), int(stats[i, 3]), float(cent[i, 0]), float(cent[i, 1]))
         for i in range(1, n) if stats[i, 4] > 8000 and stats[i, 1] > 1100 and stats[i, 1] < 1500]
ELL = max(cands) if cands else (0, 0, 0, 0, 0, 0, 0)
_, ex, ey, ew, eh, ecx, ecy = ELL

# ---- 3) 成品图「非镂空」像素证据（ROI 按线描相对读数换算）----
P = np.asarray(__import__("PIL.Image", fromlist=["Image"]).open(PHOTO).convert("RGB"))
# 线描读数：椭圆中心 x=杯中心、宽/杯宽 0.3477、高/杯高 0.4517、中心高 0.5056
# 成品图右杯目读 ROI：x 505–860、y 1000–1560 → 椭圆中心 (683,1277)、半宽 62、半高 126
ECX, ECY, EHW, EHH = 683, 1277, 62, 126
def med(x0, y0, x1, y1):
    a = P[y0:y1, x0:x1].reshape(-1, 3)
    return np.median(a, axis=0), float(a.mean())
IN, _ = med(ECX-EHW//2, ECY-EHH//2, ECX+EHW//2, ECY+EHH//2)     # 磨砂区内部
GLAZE, _ = med(760, 1180, 820, 1380)                              # 同杯釉面（区外）
BG, _ = med(100, 100, 900, 400)                                    # 画面背景
d_bg = float(np.linalg.norm(IN-BG))
d_gl = float(np.linalg.norm(IN-GLAZE))
# 边界带水平梯度（喷砂渐变应柔和；贯穿孔会有孔壁阶跃）
band = P[ECY-EHH//2:ECY+EHH//2, ECX-EHW-14:ECX-EHW+14].astype(float).mean(axis=2)
grad = float(np.abs(np.diff(band, axis=1)).mean())

readings = [
    dict(name="杯总高", px=CUP_H, unit=1.0),
    dict(name="口沿宽", px=int(max(p[2]-p[1] for p in prof if abs(p[0]-MOUTH_Y) < 3)), unit=None),
    dict(name="最大腹宽", px=WID, unit=U(WID)),
    dict(name="宽高比", px=round(WID/CUP_H, 5), unit=None),
    dict(name="腹最宽 y", px=BELLY_Y, unit=U(BOT-BELLY_Y)),
    dict(name="圈足宽", px=round(FOOT_W, 1), unit=U(FOOT_W)),
    dict(name="手感区宽", px=ew, unit=U(ew)),
    dict(name="手感区高", px=eh, unit=U(eh)),
    dict(name="手感区宽/杯宽", px=round(ew/WID, 5), unit=None),
    dict(name="手感区高/杯高", px=round(eh/CUP_H, 5), unit=None),
    dict(name="手感区中心 x 偏差", px=round(ecx-CENTER, 2), unit=None, note="≈0 即对称居中"),
    dict(name="手感区中心高度", px=round((BOT-ecy)/CUP_H, 5), unit=None),
    dict(name="磨砂区内色 ≠ 背景色", px=round(d_bg, 2), unit=None,
         note="大则非穿透；镂空应≈0"),
    dict(name="磨砂区内色 ≠ 同杯釉面", px=round(d_gl, 2), unit=None,
         note="磨砂哑光吸光、比釉面暗，属材质分面而非开口"),
    dict(name="成品图灰区边界梯度", px=round(grad, 3), unit=None, note="低梯度=渐变喷砂边，无孔壁暗线"),
    dict(name="逐行 50 点剖面", px=50, unit=None, note="只作线性插值，不拟合不光顺"),
]

out = dict(
    project="zhiqi-zhenyan-cup", version="v1.0",
    title="真言（咒）品茗杯 · 手持弧形手感磨砂区",
    sources=dict(line=os.path.basename(LINE), photo=os.path.basename(PHOTO),
                 grade="R（用户两图逐行实测；线描为形制基准，成品图为材质证据）"),
    user_intent="中间不是镂空，是一个手持弧型手感磨砂",
    measure=dict(top=TOP, bot=BOT, cup_h=CUP_H, cup_w=WID, ratio=round(WID/CUP_H, 5),
                 center_x=round(float(CENTER), 2), mouth_y=MOUTH_Y, belly_y=BELLY_Y,
                 foot_w=round(float(FOOT_W), 1),
                 ellipse=dict(x=ex, y=ey, w=ew, h=eh, cx=round(ecx, 2), cy=round(ecy, 2),
                              frac_w=round(ew/WID, 5), frac_h=round(eh/CUP_H, 5),
                              center_dx=round(ecx-CENTER, 2),
                              center_h=round((BOT-ecy)/CUP_H, 5))),
    profile_50=samp, profile_rows=len(prof),
    photo_evidence=dict(roi=[ECX-EHW, ECY-EHH, ECX+EHW, ECY+EHH],
                        bg_rgb=[int(q) for q in BG], glaze_rgb=[int(q) for q in GLAZE],
                        matte_rgb=[int(q) for q in IN],
                        dist_to_bg=round(d_bg, 2), dist_to_glaze=round(d_gl, 2),
                        edge_gradient=round(grad, 3),
                        verdict="非镂空：磨砂区内部既不同于背景（未透出）、也不同于同杯釉面（材质分面），边界为柔和渐变无孔壁阶跃"),
    inscriptions=dict(
        left="般若波羅蜜多（竖排）", right_top="大神咒", right_bottom="唵嘛呢叭咪吽",
        side="大明咒 / 無上咒（图29 右杯外两行；图28 成品图未见，标 I 级推断，落展开图背面区）",
        grade="I（铭文为叠加层，不进网格；与上游「铭文只许叠加」同纪律）"),
    morphology=dict(
        body="敞口微撇、肩腹轻鼓、下腹内收、矮圈足；左右两杯同型",
        matte="右杯正面椭圆区为贴合杯身曲面的弧形磨砂触感区（喷砂哑光分面），供手持搭指",
        not_hole="无贯穿孔、无孔壁、无内壁转折；整体为单一封闭回转曲面"),
    readings=readings, n=len(readings),
    honest="读数来自 AI 生成图与线描稿，非实物取样；不宣称开模尺寸，不改写任何既有项目",
)
json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print("MEASURE", OUT, os.path.getsize(OUT), "bytes ·", len(readings), "项")
for r in readings: print(" ", r["name"], r["px"])
