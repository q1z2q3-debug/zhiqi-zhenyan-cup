# -*- coding: utf-8 -*-
"""压手杯新版 · 逐行实测两图，产出 50 点剖面与器形读数。

口径借上游：逐行实测、只作线性插值；推断与实测分开标注；ROI 限定避免水印入账。
主证据＝曲面网格线框（蓝线白底）；成品照只作釉色/口沿形态佐证，不同缩放不取比值。
输出 cases/yashou/assets/yashou_measure.json
"""
import json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
REF = os.path.join(CASE, "reference")
ASSETS = os.path.join(CASE, "assets")
WIRE = os.path.join(REF, "压手杯_曲面网格线框.png")
PHOTO = os.path.join(REF, "压手杯_青白釉成品.png")

g = np.asarray(Image.open(WIRE).convert("RGB")).astype(float).mean(2)
ink = g < 205
X0, X1, Y0, Y1 = 200, 1150, 400, 1520
rows = []
for y in range(Y0, Y1):
    xx = np.where(ink[y, X0:X1])[0]
    if len(xx) > 4:
        rows.append((y, int(xx.min()+X0), int(xx.max()+X0), int(xx.max()-xx.min())))

# 口沿外缘：y 430–500 的最宽行（撇口最大半径）
RIM_ROWS = [r for r in rows if 430 <= r[0] <= 500]
RIM_Y, RIM_W = max(RIM_ROWS, key=lambda q: q[3])[0], max(q[3] for q in RIM_ROWS)
# 束颈：y 540–620 的最窄行
NECK_ROWS = [r for r in rows if 540 <= r[0] <= 620]
NECK_Y, NECK_W = min(NECK_ROWS, key=lambda q: q[3])[0], min(q[3] for q in NECK_ROWS)
# 鼓腹最大宽
BELLY_Y, BELLY_W = max(rows, key=lambda q: q[3])[0], max(q[3] for q in rows)
# 足部：y 1360–1395 取稳定宽（下收末端、平底起）
FOOT_ROWS = [r for r in rows if 1360 <= r[0] <= 1395]
FOOT_W = float(np.median([q[3] for q in FOOT_ROWS]))
# 底：最后一条有效宽行（椭圆前缘收口）
BOTTOM_Y = max(q[0] for q in rows if q[3] > 60)

FOOT_Y = min(q[0] for q in FOOT_ROWS)
H = FOOT_Y-RIM_Y                       # 杯主体高 px（口沿外缘 → 足圈）
U = lambda px: round(px/H, 6)          # 模型单位：杯高 = 1.0
# 模型 t：底 t=0，口 t=1（与 build_yashou 的 r_out(t) 同向）
def t_of(y): return round(1.0-(y-RIM_Y)/H, 6)
def r_of(w): return round(w/(2*H), 6)

# 50 点剖面：y 从口沿外缘到足圈（底椭圆前缘是透视投影，不进剖面）
P50 = []
for i in range(50):
    y = RIM_Y+(FOOT_Y-RIM_Y)*i/49
    best = min(rows, key=lambda q: abs(q[0]-y))
    P50.append([t_of(y), r_of(best[3])])
P50 = [q for q in P50 if q[0] > 0] + [[0.0, r_of(FOOT_W)]]
P50.sort(key=lambda q: q[0])

# 线框参考的唇缘同心纬环数（y 430–480 连续深线行）
LIP_ROWS = [q[0] for q in rows if 430 <= q[0] <= 480]
# 经线数：在鼓腹行 y=BELLY_Y 数深线连续段（纵向网格交点近似）
belly_line = ink[BELLY_Y, X0:X1]
seg = np.diff(np.r_[0, belly_line.astype(int), 0])
N_MERIDIAN = int((seg == 1).sum())
# 纬环数：中心列 x=676 的深线局部峰
col = g[400:1520, 676]
peaks = [400+i for i in range(1, len(col)-1) if col[i] < 205 and col[i] <= col[i-1] and col[i] <= col[i+1]]
N_LAT = len(peaks)

# 成品照佐证：口沿高光与内壁暗区（同图内相对读数，不与线框混算）
p = np.asarray(Image.open(PHOTO).convert("RGB")).astype(float).mean(2)
C = 664
pc = p[380:700, C]
PHOTO_RIM_Y = int(np.argmax(pc))+380          # 口沿亮峰
PHOTO_BG = float(np.median(p[380:420, 10:60]))
PHOTO_INNER = float(np.median(p[PHOTO_RIM_Y+10:PHOTO_RIM_Y+45, 560:760]))
PHOTO_GLAZE = float(np.median(p[900:1000, 500:600]))

out = dict(
    project="zhiqi-zhenyan-cup / cases/yashou", version="v2.0",
    title="压手杯新版 · 逐行实测", user_intent="压手杯，新版",
    sources=dict(wire=os.path.basename(WIRE), photo=os.path.basename(PHOTO),
                 grade="R（线框逐行实测）+ I（壁厚/唇弧推定）"),
    scale=dict(H_px=H, rim_y=RIM_Y, bottom_y=BOTTOM_Y, unit="杯高=1.0"),
    readings=[
        dict(name="杯高", px=H, grade="R"),
        dict(name="口沿外缘宽", px=RIM_W, unit=U(RIM_W), t=t_of(RIM_Y), grade="R"),
        dict(name="束颈最窄宽", px=NECK_W, unit=U(NECK_W), t=t_of(NECK_Y), grade="R"),
        dict(name="鼓腹最大宽", px=BELLY_W, unit=U(BELLY_W), t=t_of(BELLY_Y), grade="R"),
        dict(name="足宽", px=FOOT_W, unit=U(FOOT_W), grade="R"),
        dict(name="宽高比", px=round(BELLY_W/H, 5), grade="R"),
        dict(name="口/腹", px=round(RIM_W/BELLY_W, 5), grade="R"),
        dict(name="颈/腹", px=round(NECK_W/BELLY_W, 5), grade="R"),
        dict(name="足/腹", px=round(FOOT_W/BELLY_W, 5), grade="R"),
        dict(name="线框纬环数", px=N_LAT, grade="R"),
        dict(name="线框经线段数（鼓腹行）", px=N_MERIDIAN, grade="R"),
        dict(name="唇缘同心纬环行数", px=len(LIP_ROWS), grade="R"),
        dict(name="成品照口沿亮峰 y", px=PHOTO_RIM_Y, grade="R", source="photo"),
        dict(name="成品照背景/内壁/釉面灰度", px=[round(PHOTO_BG, 1), round(PHOTO_INNER, 1), round(PHOTO_GLAZE, 1)],
             grade="R", source="photo", note="内壁暗于釉面 → 渐暗内壁可见，非平涂"),
    ],
    profile_50=P50, n_profile=50,
    model_intent=dict(
        verdict="敞口外撇 + 束颈 + 鼓腹 + 下收矮足；圆滑卷边唇缘 + 渐暗内壁",
        grade="A（环向等分与正交派生）+ I（壁厚 0.045、唇弧 H 0.024）",
        note="剖面逐行实测只作线性插值；唇缘沿用 v1.5 半椭圆弧卷边口径（G¹ 切向连续）"),
    honest="读数来自 AI 生成线框/成品照，非实物取样；不宣称开模尺寸，不得标复刻完成",
)
json.dump(out, open(os.path.join(ASSETS, "yashou_measure.json"), "w"), ensure_ascii=False, indent=1)
print("MEASURE_YASHOU · 50 点剖面 ·", len(out["readings"]), "项读数")
for r in out["readings"]: print(" ", r["name"], r["px"])
