# -*- coding: utf-8 -*-
"""对照板 + 手持弧形手感磨砂专页（含非镂空证据可视化）。"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, REF, SHOTS, font_path
F = font_path()
def f(s): return ImageFont.truetype(F, s)
G = json.load(open(os.path.join(ASSETS, "geom.json")))
M = json.load(open(os.path.join(ASSETS, "cup_measure.json")))
E = json.load(open(os.path.join(ASSETS, "eval.json")))
HP = json.load(open(os.path.join(ASSETS, "haptic.json")))
BG = (248, 245, 236); INK = (51, 50, 47); INK2 = (120, 118, 112)
LINE = (214, 208, 194); ACC = (168, 72, 48); BLUE = (58, 96, 122); GRN = (58, 110, 92)
def load(p): return Image.open(p).convert("RGB")
def contain(im, bw, bh):
    w, h = im.size; s = min(bw/w, bh/h)
    return im.resize((max(1, int(w*s)), max(1, int(h*s))), Image.LANCZOS)

# ---- 1) 对照板 ----
W, H = 1600, 1800
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
d.text((W/2, 40), "真言（咒）品茗杯 · 三图参考与本项目七档对照", font=f(33), fill=INK, anchor="mm")
d.text((W/2, 78), "用户两图 ｜ 同一封闭曲面派生：展开 / 线稿 / 三维 / 双杯 / 拓扑四视 / 线稿三维 / 杯口圆滑卷边 ｜ v1.5 圆弧卷边", font=f(16), fill=INK2, anchor="mm")
items = [
    ("线描稿 · 形制基准", os.path.join(REF, "CMP_20261214214515352_4109f752.jpeg")),
    ("AI 成品图 · 材质证据", os.path.join(REF, "CMP_20261214215028190_d18edafc.png")),
    ("③ 展开长卷", os.path.join(SHOTS, "shot_unfold.png")),
    ("② 线稿三视", os.path.join(SHOTS, "shot_wire.png")),
    ("① 三维釉面", os.path.join(SHOTS, "shot_solid.png")),
    ("④ 双杯并置 + 凹弧剖面", os.path.join(SHOTS, "shot_pair.png")),
    ("⑤ 完整拓扑四视图", os.path.join(SHOTS, "shot_topo4.png")),
    ("矢量完整拓扑线框四视图", os.path.join(ASSETS, "真言品茗杯_完整拓扑线框四视图.png")),
    ("M 磨砂高亮", os.path.join(SHOTS, "shot_matte.png")),
    ("⑥ 线稿三维 · 可旋转", os.path.join(SHOTS, "shot_wire3d.png")),
    ("⑥ 拖拽旋转后（实测 Δyaw 1.44）", os.path.join(SHOTS, "shot_wire3d_rotated.png")),
    ("⑥ Q 剔背面 / 衬底叠加", os.path.join(SHOTS, "shot_wire3d_cull.png")),
    ("⑦ 杯口复刻专页", os.path.join(SHOTS, "shot_rim.png")),
    ("⑥ 抽稀线 + 赭线", os.path.join(SHOTS, "shot_wire3d_sparse_matte.png")),
    ("线框参考 · 圆滑卷边", os.path.join(REF, "CMP_20261214231344203_01c5f499.png")),
    ("K 凹弧等高线 + 参考衬底", os.path.join(SHOTS, "shot_contour.png")),
]
for i, (name, p) in enumerate(items):
    x = 20+(i % 4)*395; y = 120+(i//4)*350
    d.rectangle([x, y, x+380, y+330], outline=LINE, width=1)
    d.text((x+190, y+16), name, font=f(15), fill=INK, anchor="mm")
    pic = contain(load(p), 360, 285)
    im.paste(pic, (x+(380-pic.size[0])//2, y+34+(285-pic.size[1])//2))
d.text((60, 1530), "核心裁决：中间不是镂空，是手持弧形手感磨砂 —— 同一封闭曲面上的 C¹ 凹弧触感面 + 哑光面片标记", font=f(19), fill=ACC)
rows = [
    "非镂空硬判据：边界边 "+str(G["BND"])+" ｜ χ "+str(G["chi"])+" ｜ 亏格 "+str(G["genus"])
      +" ｜ 共曲面径向残差 " + ("%.1e" % G["matte"]["radial_residual"])
      +" ｜ 凹深 "+str(G["dish_depth"]),
    "成品图像素：磨砂区内色 ≠ 背景 "+str(M["photo_evidence"]["dist_to_bg"])
      +"（未透出）；≠ 同杯釉面 "+str(M["photo_evidence"]["dist_to_glaze"])+"（材质分面）",
    "复刻读数：宽/杯宽 "+str(M["measure"]["ellipse"]["frac_w"])+" ｜ 高/杯高 "
      +str(M["measure"]["ellipse"]["frac_h"])+" ｜ 中心偏差 "+str(M["measure"]["ellipse"]["center_dx"])+" px",
    "接缝比 "+str(E["seam"]["ratio"])+" ｜ 凹弧裁决 "+HP["verdict"]+" "+str(HP["pass_n"])+"/"+str(HP["check_n"])
      +"（8 候选采纳 1 否决 7）｜ 偏角 p95 "+str(HP["adopted_row"]["normal_dev_p95"])+"°",
    "矢量四视图：完整边 "+str(G["E"])+" × 4 视全画 ｜ 磨砂边界 78 赭色单列 ｜ 纯 path 零外链 ｜ 深度五档色阶",
    "⑦ 杯口：12 环半椭圆圆弧卷边（H=0.024 / 取消外撇 / G¹ 切向连续 / C¹ 跳变 0.005823）＋渐暗内壁；K 凹弧同心等高线",
    "R 线框参考：外缘宽 318 px ｜ 同心纬环 24 道 ｜ 环带宽/半径 0.11321（模型 0.13589）｜ 内壁可见纬线 19",
    "⑥ 线稿三维：拖拽自由旋转（Δyaw 1.44 / Δpitch 0.42）｜ F 完整 26784·抽稀 18061 ｜ R 自转 ｜ Q 剔背面 ｜ K 等高线",
    "自检 "+str(G["selfcheck"]["pass_n"])+"/"+str(G["selfcheck"]["check_n"])
      +" ｜ 判据 "+str(E["pass_n"])+"/"+str(E["check_n"])+" ｜ 闸门 15/15 ｜ 七档零外链 2.42 MB",
]
for i, t in enumerate(rows): d.text((60, 1560+i*26), "· "+t, font=f(15), fill=INK if i == 0 else INK2)
im.save(os.path.join(ASSETS, "真言品茗杯_对照板.png"), "PNG", optimize=True)

# ---- 2) 手感区专页 ----
W2, H2 = 1500, 1180
im2 = Image.new("RGB", (W2, H2), BG); d = ImageDraw.Draw(im2)
d.text((W2/2, 40), "手持弧形手感磨砂区 · 专页", font=f(34), fill=INK, anchor="mm")
d.text((W2/2, 80), "用户裁决「中间不是镂空」：椭圆是贴合杯身曲面的哑光触感分面，非贯穿孔", font=f(17), fill=INK2, anchor="mm")
# 左：成品图放大
pic = contain(load(os.path.join(REF, "CMP_20261214215028190_d18edafc.png")), 620, 900)
im2.paste(pic, (50+(620-pic.size[0])//2, 130))
d.text((360, 1050), "AI 成品图：椭圆深灰渐变、无孔壁亮线、未透出背景", font=f(15), fill=INK2, anchor="mm")
# 右：模型三视 + 证据表
tri = contain(load(os.path.join(ASSETS, "般若真言杯_三视图.png")), 720, 600)
im2.paste(tri, (740, 140))
d.rectangle([740, 770, 1450, 1100], outline=LINE, width=1)
d.text((760, 792), "非镂空 · 四条独立证据", font=f(20), fill=ACC)
ev = [
    "① 拓扑：边界边 0 ／ χ 2 ／ 亏格 0，无内边界、无贯穿孔",
    "② 几何：磨砂区 240 面片全属同一外壁曲面，径向残差 5.6e-17",
    "③ 像素：区内色 ≠ 背景 117.32、≠ 同杯釉面 41.22，边界梯度 4.511",
    "④ 实现：面片标记而非布尔挖孔；铭文只叠加，被否稿另库留痕",
    "⑤ 凹弧：D=0.024（I 级推定）径向内收 249 顶点，C¹ 0.0040、壁厚余量 0.0210、偏角 16.13°",
]
for i, t in enumerate(ev): d.text((760, 840+i*46), t, font=f(16), fill=INK)
d.text((760, 1060), "读数来自 AI 生成图／线描稿，非实物取样，不宣称开模尺寸", font=f(14), fill=INK2)
im2.save(os.path.join(ASSETS, "真言品茗杯_手感磨砂区专页.png"), "PNG", optimize=True)
print("IMAGES 对照板 + 手感磨砂区专页 done")
