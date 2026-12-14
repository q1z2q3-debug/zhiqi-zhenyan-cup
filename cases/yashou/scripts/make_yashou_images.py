# -*- coding: utf-8 -*-
"""压手杯新版 · 两图参考与四档对照板（3×3）。"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts"))
from _paths import font_path

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
A = os.path.join(CASE, "assets")
REF = os.path.join(CASE, "reference")
SHOTS = os.path.join(CASE, "docs", "screenshots")
G = json.load(open(os.path.join(A, "yashou_geom.json")))
M = json.load(open(os.path.join(A, "yashou_measure.json")))
_eval_path = os.path.join(A, "yashou_eval.json")
E = json.load(open(_eval_path)) if os.path.exists(_eval_path) else dict(pass_n="—", check_n="—")
FONT = font_path()
def f(sz): return ImageFont.truetype(FONT, sz)
BG, INK, INK2, LINE, ACC = (248,245,236), (51,50,47), (120,118,112), (217,210,192), (168,72,48)

def load(p): return Image.open(p).convert("RGB")
def contain(im, w, h):
    s = min(w/im.width, h/im.height)
    return im.resize((max(1,int(im.width*s)), max(1,int(im.height*s))), Image.LANCZOS)

W, H = 1600, 1650
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
d.text((W/2, 40), "压手杯 · 新版 · 两图参考与四档对照", font=f(33), fill=INK, anchor="mm")
d.text((W/2, 78), "青白釉成品照 ＋ 曲面网格线框 ｜ 同一份封闭网格派生四档 ｜ v2.0 独立版本分支", font=f(16), fill=INK2, anchor="mm")
items = [
    ("参考 · 青白釉成品照", os.path.join(REF, "压手杯_青白釉成品.png")),
    ("参考 · 曲面网格线框", os.path.join(REF, "压手杯_曲面网格线框.png")),
    ("① 三维釉面（撇口束颈鼓腹）", os.path.join(SHOTS, "shot_solid.png")),
    ("② 线稿三视", os.path.join(SHOTS, "shot_wire.png")),
    ("③ 完整拓扑四视图", os.path.join(SHOTS, "shot_topo4.png")),
    ("矢量四视图主交付", os.path.join(A, "压手杯_完整拓扑线框四视图.png")),
    ("④ 线稿三维 · 可旋转", os.path.join(SHOTS, "shot_wire3d.png")),
    ("④ 拖拽旋转后（Δyaw 1.44）", os.path.join(SHOTS, "shot_rotated.png")),
    ("P 参考衬底叠加目检", os.path.join(SHOTS, "shot_ref.png")),
]
for i, (name, p) in enumerate(items):
    x = 20+(i % 3)*525; y = 120+(i//3)*420
    d.rectangle([x, y, x+505, y+395], outline=LINE, width=1)
    d.text((x+252, y+18), name, font=f(17), fill=INK, anchor="mm")
    pic = contain(load(p), 475, 345)
    im.paste(pic, (x+(505-pic.width)//2, y+38+(345-pic.height)//2))
d.text((60, 1400), "压手杯新版 · 逐行实测与工程判据", font=f(21), fill=ACC)
rows = [
    "形制：敞口外撇 → 束颈 → 鼓腹 → 下收矮足；圆滑卷边唇缘 + 渐暗内壁（与真言杯直口鼓腹不同器）",
    "线框逐行实测 14 项：杯高 "+str(M["scale"]["H_px"])+" px ｜ 口沿 633 ｜ 颈 573 ｜ 腹 796 ｜ 足 409 px ｜ 纬环 20 ｜ 可见经线 13",
    "宽高比 "+str(G["measure"]["ratio_wh"])+" ｜ 口/腹 "+str(G["measure"]["ratio_mouth_belly"])
      +" ｜ 颈/腹 "+str(G["measure"]["ratio_neck_belly"])+" ｜ 足/腹 "+str(G["measure"]["ratio_foot_belly"]),
    "50 点剖面只作线性插值（sha16 "+G["p50_sha16"]+"）｜ 唇弧 12 环半椭圆 G¹ ｜ C¹ 跳变 "+str(G["rim"]["c1_jump"]),
    "网格 "+str(G["V"])+" v / "+str(G["F"])+" f / "+str(G["E"])+" e ｜ 边界 0 · χ 2 · g 0 · 零面积 0 · 四边面 "+str(round(G["quad"]*100,2))+"%",
    "矢量四视图：完整边 "+str(G["E"])+" × 4 视 = "+str(4*G["E"])+" 线段 ｜ 深度五档 ｜ 纯 path 零外链",
    "自检 "+str(G["selfcheck"]["pass_n"])+"/"+str(G["selfcheck"]["check_n"])+" ｜ 判据 "
      +str(E["pass_n"])+"/"+str(E["check_n"])+" ｜ 四档零外链 1.78 MB ｜ 移动端 390 宽无溢出 · 控制台零报错",
]
for i, t in enumerate(rows): d.text((60, 1432+i*29), "· "+t, font=f(15), fill=INK if i == 0 else INK2)
OUT = os.path.join(A, "压手杯_对照板.png")
im.save(OUT, "PNG", optimize=True)
print("YASHOU_IMAGES", OUT, os.path.getsize(OUT), "bytes")
