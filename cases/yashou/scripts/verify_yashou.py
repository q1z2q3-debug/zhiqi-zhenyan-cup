# -*- coding: utf-8 -*-
"""压手杯新版 · 离线判据 + 闸门（借上游「发布前总闸门」纪律）。

输出 assets/yashou_eval.json + assets/yashou_gate.json
"""
import json, os, sys, re, hashlib, subprocess, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
A = os.path.join(CASE, "assets")
REF = os.path.join(CASE, "reference")
SHOTS = os.path.join(CASE, "docs", "screenshots")
G = json.load(open(os.path.join(A, "yashou_geom.json")))
M = json.load(open(os.path.join(A, "yashou_measure.json")))
TE = json.load(open(os.path.join(A, "yashou_topo_edges.json")))
TV = json.load(open(os.path.join(A, "yashou_topo_views.json")))
VF = json.load(open(os.path.join(A, "yashou_verify.json")))
H = open(os.path.join(A, "压手杯_新版.html"), encoding="utf-8").read()
SVG = open(os.path.join(A, TV["svg"]), encoding="utf-8").read()

CK = []
def ck(name, exp, got, ok): CK.append([name, bool(ok), str(exp), str(got)])

ck("两张参考图入库", 2, sum(1 for q in os.listdir(REF) if q.endswith(".png")),
   sum(1 for q in os.listdir(REF) if q.endswith(".png")) == 2)
ck("逐行实测 14 项读数", 14, M["readings"].__len__(), len(M["readings"]) == 14)
ck("50 点剖面（逐行实测只作线性插值）", 50, len(G["profile_50"]), len(G["profile_50"]) == 50)
ck("剖面哈希一致", G["p50_sha16"],
   hashlib.sha256(json.dumps(M["profile_50"]).encode()).hexdigest()[:16],
   G["p50_sha16"] == hashlib.sha256(json.dumps(M["profile_50"]).encode()).hexdigest()[:16])
ck("封闭曲面（边界 0 / χ 2 / g 0）", "0/2/0", f"{G['BND']}/{G['chi']}/{G['genus']}",
   G["BND"] == 0 and G["chi"] == 2 and G["genus"] == 0)
ck("零面积退化面 0", 0, G["ZERO"], G["ZERO"] == 0)
ck("四边面占比 > 98%", ">98%", round(G["quad"]*100, 2), G["quad"] > .98)
ck("构建自检 14/14", "14/14", f"{G['selfcheck']['pass_n']}/{G['selfcheck']['check_n']}",
   G["selfcheck"]["pass_n"] == 14 == G["selfcheck"]["check_n"])
ck("圆弧卷边 12 环 G¹", 12, G["rim"]["k"], G["rim"]["k"] == 12 and G["rim"]["mono"])
ck("唇缘 C¹ 跳变 < 0.012", "<0.012", G["rim"]["c1_jump"], G["rim"]["c1_jump"] < .012)
ck("撇口：口沿半径 < 鼓腹半径", True, G["rim"]["r1"] < max(q[1] for q in G["profile_50"]),
   G["rim"]["r1"] < max(q[1] for q in G["profile_50"]))
ck("束颈存在", True, G["selfcheck"]["items"][10][1], G["selfcheck"]["items"][10][1])
ck("完整边集 = 成品网格 E", G["E"], len(TE["edges"]), len(TE["edges"]) == G["E"])
ck("宽高比 / 口腹 / 颈腹 / 足腹入账", 4,
   sum(1 for k in ("ratio_wh","ratio_mouth_belly","ratio_neck_belly","ratio_foot_belly") if k in G["measure"]),
   all(k in G["measure"] for k in ("ratio_wh","ratio_mouth_belly","ratio_neck_belly","ratio_foot_belly")))
try:
    R = ET.fromstring(SVG); PARSE = True
except Exception:
    R = None; PARSE = False
NS = "{http://www.w3.org/2000/svg}"
PATHS = R.findall(".//"+NS+"path") if PARSE else []
IMGS = R.findall(".//"+NS+"image") if PARSE else []
NCMD = sum(len(re.findall(r"[ML]", q.get("d", ""))) for q in PATHS)
EXP_CMD = 2*(TV["n_segments"]+8)
ck("SVG 合法 XML 且纯矢量", "OK / image 0", f"{PARSE} / {len(IMGS)}", PARSE and not IMGS)
ck("SVG 零外链", 0, SVG.count('href="http')+SVG.count('src="http'),
   SVG.count('href="http')+SVG.count('src="http') == 0)
ck("四视图逐视全画（不抽稀）", EXP_CMD, NCMD, TV["n_segments"] == 4*G["E"] and NCMD == EXP_CMD)
ck("深度五档色阶", 5, TV["n_levels"], TV["n_levels"] == 5 and len(PATHS) >= 4*5)
ck("四视图正交派生同一比例", 4, len(TV["views"]), len(TV["views"]) == 4 and TV["scale"] == 250.0)
ck("SVG 体积 ≤ 3.0 MB", "≤3.0", round(TV["svg_bytes"]/1e6, 3), TV["svg_bytes"] <= 3.0e6)
ck("PNG 预览齐备", 3, sum(1 for q in (TV["png"], "压手杯_线稿三视图.png", "压手杯_对照板.png") if os.path.exists(os.path.join(A, q))),
   all(os.path.exists(os.path.join(A, q)) for q in (TV["png"], "压手杯_线稿三视图.png", "压手杯_对照板.png")))
ck("页面四档齐备", 4, sum(1 for q in ("drawSolid","drawWire","drawTopo4","drawWire3D") if q in H),
   all(q in H for q in ("drawSolid","drawWire","drawTopo4","drawWire3D")))
ck("页面零外链", 0, H.count('src="http')+H.count('href="http'),
   H.count('src="http')+H.count('href="http') == 0)
ck("运行时四档截图齐备", 4, len(VF["modes"]), len(VF["modes"]) == 4)
ck("自由旋转实测（yaw/pitch 变化）", "|Δ|>0.5 / |Δ|>0.1",
   f"{VF['rot']['dyaw']}/{VF['rot']['dpitch']}",
   abs(VF["rot"]["dyaw"]) > .5 and abs(VF["rot"]["dpitch"]) > .1)
ck("F 抽稀 / Q 剔背面 / R 自转实测", "8992/True/True",
   f"{VF['rot']['sparse_n']}/{VF['rot']['cull']}/{VF['rot']['spin']}",
   VF["rot"]["sparse_n"] == len(G["topo"]) and VF["rot"]["cull"] and VF["rot"]["spin"])
ck("旋转后 / 剔背面 / 衬底截图齐备", 3,
   sum(1 for q in ("shot_rotated.png","shot_cull.png","shot_ref.png") if os.path.exists(os.path.join(SHOTS, q))),
   all(os.path.exists(os.path.join(SHOTS, q)) for q in ("shot_rotated.png","shot_cull.png","shot_ref.png")))
ck("移动端 390 宽无溢出", False, VF["mobile"]["overflow"], VF["mobile"]["overflow"] is False)
ck("控制台零报错", 0, len(VF["errs"]), len(VF["errs"]) == 0)

PASS = sum(1 for q in CK if q[1])
json.dump(dict(verdict="PASS" if PASS == len(CK) else "PARTIAL", pass_n=PASS, check_n=len(CK),
               checks=CK), open(os.path.join(A, "yashou_eval.json"), "w"), ensure_ascii=False, indent=1)

# ---- 闸门：复现链确定性（重跑构建，geom 逐字节相同）----
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
BEFORE = {q: sha(os.path.join(A, q)) for q in ("yashou_geom.json", TV["svg"], "压手杯_新版.html")}
env = dict(os.environ)
subprocess.run([sys.executable, os.path.join(HERE, "build_yashou.py")], capture_output=True, env=env, check=True)
subprocess.run([sys.executable, os.path.join(HERE, "topo_yashou.py")], capture_output=True, env=env, check=True)
subprocess.run([sys.executable, os.path.join(HERE, "build_yashou_html.py")], capture_output=True, env=env, check=True)
AFTER = {q: sha(os.path.join(A, q)) for q in BEFORE}
GATES = [
    ("判据全绿", PASS == len(CK)),
    ("两张参考图入库", sum(1 for q in os.listdir(REF) if q.endswith(".png")) == 2),
    ("50 点剖面哈希一致", G["p50_sha16"] == hashlib.sha256(json.dumps(M["profile_50"]).encode()).hexdigest()[:16]),
    ("封闭曲面与自检", G["BND"] == 0 and G["chi"] == 2 and G["ZERO"] == 0 and G["selfcheck"]["pass_n"] == 14),
    ("SVG 纯矢量且线段数一致", PARSE and not IMGS and NCMD == EXP_CMD),
    ("页面零外链且四档齐备", H.count('href="http') == 0 and "drawWire3D" in H),
    ("旋转交互实测", abs(VF["rot"]["dyaw"]) > .5 and VF["rot"]["cull"] and VF["rot"]["spin"]),
    ("移动端与控制台", VF["mobile"]["overflow"] is False and len(VF["errs"]) == 0),
    ("复现链确定性（geom/svg/html md5 不变）", BEFORE == AFTER),
]
GP = sum(1 for _, ok in GATES if ok)
json.dump(dict(verdict="PASS" if GP == len(GATES) else "FAIL", pass_n=GP, check_n=len(GATES),
               gates=[[n, bool(o)] for n, o in GATES], deterministic=BEFORE == AFTER),
          open(os.path.join(A, "yashou_gate.json"), "w"), ensure_ascii=False, indent=1)
print("EVAL_YASHOU", "PASS" if PASS == len(CK) else "PARTIAL", PASS, "/", len(CK))
for q in CK:
    if not q[1]: print("  FAIL", q[0], q[3])
print("GATE_YASHOU", "PASS" if GP == len(GATES) else "FAIL", GP, "/", len(GATES),
      "· 确定性", BEFORE == AFTER)
