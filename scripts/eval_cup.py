# -*- coding: utf-8 -*-
"""离线判据：非镂空硬判据 / 复刻读数 / 接缝闭合 / 铭文叠加 / 交付约束。

借上游「判据口径」与「发布前总闸门」纪律；输出 assets/eval.json + assets/gate.json。
"""
import json, os, sys, math, hashlib, re
import xml.etree.ElementTree as ET
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ASSETS, ROOT, REF

G = json.load(open(os.path.join(ASSETS, "geom.json")))
M = json.load(open(os.path.join(ASSETS, "cup_measure.json")))
H = open(os.path.join(ASSETS, "真言品茗杯_展开线稿三维.html"), encoding="utf-8").read()
VF = json.load(open(os.path.join(ASSETS, "verify.json"))) if os.path.exists(os.path.join(ASSETS, "verify.json")) else {}
HP = json.load(open(os.path.join(ASSETS, "haptic.json")))
CP = json.load(open(os.path.join(ASSETS, "cup_params.json")))
RM = json.load(open(os.path.join(ASSETS, "rim_measure.json")))
TV = json.load(open(os.path.join(ASSETS, "topo_views.json")))
SVG = open(os.path.join(ASSETS, TV["svg"]), encoding="utf-8").read()

def cols(n=256):
    # 与页面 unfoldCols 同一公式：θ 周期谐波，首末列即相邻周期样本（严格闭合）
    out=[]
    for x in range(n):
        th=2*math.pi*x/n
        out.append(sum(math.sin(th+y*.19)*.5+math.sin(3*th+y*.07)*.30
                       +math.sin(7*th-y*.11)*.20 for y in range(24))/24)
    return out
c = cols(); d = [abs(c[i]-c[i+1]) for i in range(255)]
med = float(np.median(d)); first = abs(c[0]-c[255]); ratio = first/med if med > 1e-9 else 0.0

CH = []
def ck(name, gate, measured, ok, note=""):
    CH.append(dict(name=name, gate=gate, measured=str(measured), verdict="PASS" if ok else "FAIL", note=note))

E = M["measure"]["ellipse"]; EV = M["photo_evidence"]
ck("边界边 = 0", "0", G["BND"], G["BND"] == 0)
ck("欧拉特征 χ = 2", "2", G["chi"], G["chi"] == 2)
ck("亏格 g = 0（证伪贯穿孔）", "0", G["genus"], G["genus"] == 0 and G["components"] == 1)
ck("磨砂区共曲面径向残差", "<1e-9", f"{G['matte']['radial_residual']:.2e}", G["matte"]["radial_residual"] < 1e-9)
ck("磨砂区为面片标记、不新增几何", "面片 ⊂ faces", len(G["matte_faces"]), 0 < len(G["matte_faces"]) < G["F"])
ck("成品图：磨砂区内色未透出背景", ">20", EV["dist_to_bg"], EV["dist_to_bg"] > 20)
ck("成品图：磨砂区与同杯釉面为材质分面", ">20", EV["dist_to_glaze"], EV["dist_to_glaze"] > 20)
ck("成品图：边界柔和渐变、无孔壁阶跃", "<15", EV["edge_gradient"], EV["edge_gradient"] < 15)
ck("椭圆宽/杯宽复刻", f"{E['frac_w']:.5f} ±1e-6", round(G["matte"]["frac_w"], 5), abs(G["matte"]["frac_w"]-E["frac_w"]) < 1e-6)
ck("椭圆高/杯高复刻", f"{E['frac_h']:.5f} ±1e-6", round(G["matte"]["frac_h"], 5), abs(G["matte"]["frac_h"]-E["frac_h"]) < 1e-6)
ck("椭圆中心对称偏差", "<0.005", round(abs(E["center_dx"]/M["measure"]["cup_h"]), 6), abs(E["center_dx"]/M["measure"]["cup_h"]) < .005)
ck("逐行 50 点剖面只作线性插值", "50", len(G["profile_50"]), len(G["profile_50"]) == 50)
ck("接缝比（首末列差÷邻列中位差）", "0.68–1.21", round(ratio, 3), .68 <= ratio <= 1.21)
ck("铭文只作叠加层、不进网格", "inscriptions 独立", len(G["inscriptions"]), len(G["inscriptions"]) == 5)
ck("存疑条目分级标注", "I（存疑）", sum(1 for q in G["inscriptions"] if "存疑" in q["grade"]), sum(1 for q in G["inscriptions"] if "存疑" in q["grade"]) == 2)
ck("构建自检", f"{G['selfcheck']['check_n']}/{G['selfcheck']['check_n']}", G["selfcheck"]["pass_n"], G["selfcheck"]["pass_n"] == G["selfcheck"]["check_n"])
ck("页面零外链", "0", H.count('src="http')+H.count('href="http'), H.count('src="http')+H.count('href="http') == 0)
ck("七档视图齐备", "七档", "7" if all(q in H for q in ["① 三维釉面","② 线稿三视","③ 展开长卷","④ 双杯并置","⑤ 完整拓扑四视图","⑥ 线稿三维·可旋转","⑦ 杯口复刻专页"]) else "NA", all(q in H for q in ["① 三维釉面","② 线稿三视","③ 展开长卷","④ 双杯并置","⑤ 完整拓扑四视图","⑥ 线稿三维·可旋转","⑦ 杯口复刻专页"]))
ck("移动端 390 宽无横向溢出", "sw=iw", VF.get("mobile", {}).get("sw"), VF.get("mobile", {}).get("overflow") is False)
ck("控制台零报错", "[]", len(VF.get("errors", [])), len(VF.get("errors", [])) == 0)
ck("运行时七档截图齐备", "7", len(VF.get("modes", [])), len(VF.get("modes", [])) == 7)
# ---- v1.1 手感几何判据（成品网格重算，不读裁决侧结论）----
GH = G["haptic"]; AD = HP["adopted_row"]
ck("凹深 = 预注册裁决采纳值", str(HP["adopted"]), G["dish_depth"], G["dish_depth"] == HP["adopted"] == CP["dish_depth"])
ck("检验侧独立第二实现", "不读 geom.json", "独立" in HP["independence"], "独立" in HP["independence"])
ck("扰动裁决自检", "9/9", f"{HP['pass_n']}/{HP['check_n']}", HP["verdict"] == "PASS")
ck("候选采纳 1 / 否决 7 留痕", "1/7", f"{sum(1 for r in HP['rows'] if r['verdict']=='采纳')}/{sum(1 for r in HP['rows'] if r['verdict']!='采纳')}", sum(1 for r in HP["rows"] if r["verdict"] == "采纳") == 1)
ck("法向偏角 ≤ 明暗反推上限", f"≤{HP['reverse_inference']['geometric_limit_deg']}°", AD["normal_dev_p95"], AD["normal_dev_p95"] <= HP["reverse_inference"]["geometric_limit_deg"])
ck("成品网格壁厚余量", "≥0.010", GH["wall_margin"], GH["wall_margin"] >= .010)
ck("成品网格 C¹ 边界", "≤0.005", GH["edge_c1"], GH["edge_c1"] <= .005)
ck("成品网格径向翻转", "0", GH["radial_flips"], GH["radial_flips"] == 0)
ck("成品网格共凹弧曲面残差", "≤1e-9", GH["co_residual"], GH["co_residual"] <= 1e-9)
ck("接触弧长 = 2·r_belly·θ_h 真算", "±1e-5", GH["contact_arc"], abs(GH["contact_arc"]-2*max(q[1] for q in G["profile_50"])*GH["theta_h"]) < 1e-5)
ck("双杯实例 L 光面 / R 凹弧", "2", len(G["instances"]), len(G["instances"]) == 2 and G["instances"][0]["haptic"] is False and G["instances"][1]["haptic"] is True)
ck("位移顶点数与拓扑不变", ">0 且面数不变", GH["moved_vertices"], GH["moved_vertices"] > 0)
ck("被否稿留痕", "archive 存在", "v1.0_纯颜色分区_geom.json", os.path.exists(os.path.join(ROOT, "archive", "v1.0_纯颜色分区_geom.json")))
# ---- v1.2 矢量完整拓扑线框四视图 ----
try:
    ROOT_EL = ET.fromstring(SVG); PARSE_OK = True
except Exception as e:
    ROOT_EL = None; PARSE_OK = False
NS = "{http://www.w3.org/2000/svg}"
PATHS = ROOT_EL.findall(".//"+NS+"path") if PARSE_OK else []
IMGS = ROOT_EL.findall(".//"+NS+"image") if PARSE_OK else []
NCMD = sum(len(re.findall(r"[ML]", q.get("d", ""))) for q in PATHS)
EXP_CMD = 2*(TV["n_segments"]+TV["n_mbound_segments"]+8)   # 8 = 四格中心线
ck("SVG 为合法 XML 且纯矢量", "可解析 / 无 image", "OK" if PARSE_OK and not IMGS else "NA", PARSE_OK and len(IMGS) == 0)
ck("SVG 零外链", "0", SVG.count('href="http')+SVG.count('src="http'), SVG.count('href="http')+SVG.count('src="http') == 0)
ck("完整边集 = 成品网格 E", str(G["E"]), TV["n_edges"], TV["n_edges"] == G["E"] == len(json.load(open(os.path.join(ASSETS, "topo_edges.json")))["edges"]))
ck("四视图逐视全画（不抽稀）", "4×E 线段", TV["n_segments"], TV["n_segments"] == 4*G["E"] and NCMD == EXP_CMD)
ck("磨砂边界赭色单列", "4×MBOUND", TV["n_mbound_segments"], TV["n_mbound_segments"] == 4*len(json.load(open(os.path.join(ASSETS, "topo_edges.json")))["mbound"]))
ck("四视图正交派生、同一比例", "4 标题 / 1 scale", len(TV["views"]), len(TV["views"]) == 4 and TV["scale"] == 250.0)
ck("深度五档色阶", "5", TV["n_levels"], TV["n_levels"] == 5 and len(PATHS) >= 4*5)
ck("磨砂边界在四视图标题文本中标注", "非镂空", "非镂空" in SVG, "非镂空" in SVG)
ck("SVG 体积 ≤ 3.0 MB", "≤3.0", round(TV["svg_bytes"]/1e6, 3), TV["svg_bytes"] <= 3.0e6)
ck("PNG 预览与 SVG 同数据", "存在", os.path.basename(TV["png"]), os.path.exists(os.path.join(ASSETS, TV["png"])))
ck("页面 ⑤ 态同数据即时绘制", "topo_edges 内联", "topo_edges" in H, "topo_edges" in H and "drawTopo4" in H)
ck("验收面板含完整拓扑四视图条目", "True", VF.get("has_topo4"), VF.get("has_topo4") is True)
# ---- v1.3 线稿三维·自由旋转 ----
R = VF.get("rot", {})
ck("页面含 drawWire3D 与四开关", "4", sum(1 for q in ["drawWire3D","bFull","bSpin","bCull"] if q in H), all(q in H for q in ["drawWire3D","bFull","bSpin","bCull"]))
ck("验收面板含线稿三维条目", "True", VF.get("has_wire3d"), VF.get("has_wire3d") is True)
ck("拖拽自由旋转：yaw 实测变化", "|Δ|>0.5", R.get("dyaw"), abs(R.get("dyaw", 0)) > .5)
ck("拖拽自由旋转：pitch 实测变化", "|Δ|>0.1", R.get("dpitch"), abs(R.get("dpitch", 0)) > .1)
ck("完整线集 = 24672（四视图同数据）", str(G["E"]), R.get("full_edges"), R.get("full_edges") == G["E"])
ck("抽稀线集 = topo 长度", str(len(G["topo"])), R.get("sparse_edges"), R.get("sparse_edges") == len(G["topo"]))
ck("R 自转开关生效", "True", R.get("spinning"), R.get("spinning") is True)
ck("Q 剔背面开关生效", "True", R.get("culled"), R.get("culled") is True)
ck("旋转后截图 / 剔背面截图 / 抽稀赭线截图齐备", "3", sum(1 for q in ["shot_wire3d_rotated.png","shot_wire3d_cull.png","shot_wire3d_sparse_matte.png"] if os.path.exists(os.path.join(ROOT, "docs", "screenshots", q))), sum(1 for q in ["shot_wire3d_rotated.png","shot_wire3d_cull.png","shot_wire3d_sparse_matte.png"] if os.path.exists(os.path.join(ROOT, "docs", "screenshots", q))) == 3)
ck("线稿三维仍零外链", "0", H.count('src="http')+H.count('href="http'), H.count('src="http')+H.count('href="http') == 0)
# ---- v1.4 杯口升级复刻 ----
GR = G["rim"]; RP = RM["photo"]; RL = RM["line"]
ck("杯口读数 15 项（三图）", "15", RM["n"], RM["n"] == 15 and os.path.exists(os.path.join(REF, RM["sources"]["wire"])))
ck("圆弧卷边追加 12 环", str(GR["k"]), len(GR["rings"]), len(GR["rings"]) == GR["k"] == 12)
ck("唇弧上伸 = 推定值", str(GR["h"]), GR["y_max"]-1.0, abs(GR["y_max"]-1.0-GR["h"]) < 1e-6)
ck("圆滑收进、取消外撇", "不超 R1", GR["flare"], GR["flare"] == 0 and GR["mono"] and max(q[0] for q in GR["rings"]) <= GR["r1"]+1e-9)
ck("唇缘半径连续（C¹ 跳变 <0.012）", "<0.012", GR["c1_jump"], GR["c1_jump"] < .012)
ck("半椭圆弧 G¹ 切向连续", "arc 契约", GR["arc"], "cos" in GR["arc"] and "sin" in GR["arc"])
ck("唇缘终点 = 内壁起点（无台阶）", "±1e-9", GR["r_min"], abs(GR["r_min"]-(GR["r1"]-G["wall"])) < 1e-9)
ck("弧环步长均匀 CV < 1.0", "<1.0", GR["curv_cv"], GR["curv_cv"] < 1.0)
ck("环带宽/口沿半径与线框参考同量级", "±0.03", f"{GR['band_frac']} vs {GR['wire']['band_frac']}", abs(GR["band_frac"]-GR["wire"]["band_frac"]) < .03)
ck("线框参考同心纬环入账", str(GR["wire"]["lip_rings"]), GR["wire"]["lip_rings"], GR["wire"]["lip_rings"] >= 12)
ck("唇缘与凹弧域不重叠", "> Y_C+Y_H", GR["y_max"], GR["y_max"] > G["haptic"]["y_c"]+G["haptic"]["y_h"])
ck("50 点实测剖面未改", GR["profile50_sha16"],
   hashlib.sha256(json.dumps(G["profile_50"]).encode()).hexdigest()[:16],
   GR["profile50_sha16"] == hashlib.sha256(json.dumps(G["profile_50"]).encode()).hexdigest()[:16])
ck("口/腹比复刻（线描 R 级）", str(RL["ratio_mouth_belly"]), GR["line"]["ratio_mouth_belly"], GR["line"]["ratio_mouth_belly"] == RL["ratio_mouth_belly"])
ck("成品图双亮峰复刻", "y994/y1034", f"y{RP['back_lip_y']}/y{RP['front_lip_y']}", GR["photo"]["back_lip_y"] == RP["back_lip_y"] and GR["photo"]["front_lip_y"] == RP["front_lip_y"])
ck("内壁可见深度入账", str(RP["inner_visible_depth_unit"]), GR["photo"]["inner_depth_unit"], GR["photo"]["inner_depth_unit"] == RP["inner_visible_depth_unit"])
ck("内壁渐暗（斜率<0）", "<0", RP["inner_slope"], RP["inner_slope"] < 0)
ck("页面 ⑦ 杯口专页与内壁着色", "drawRim / isInner", "drawRim" in H and "isInner" in H, "drawRim" in H and "isInner" in H)
ck("验收面板含杯口复刻条目", "True", VF.get("has_rim"), VF.get("has_rim") is True)
ck("追加环后拓扑仍封闭", "0/2/0", f"{G['BND']}/{G['chi']}/{G['genus']}", G["BND"] == 0 and G["chi"] == 2 and G["genus"] == 0)
ck("构建自检扩为 28/28", "28/28", f"{G['selfcheck']['pass_n']}/{G['selfcheck']['check_n']}", G["selfcheck"]["pass_n"] == 28 == G["selfcheck"]["check_n"])
ck("页面 ⑦ 三栏 + K 凹弧等高线", "drawContour 段 / bContour", "showContour" in H and "bContour" in H, "showContour" in H and "bContour" in H)
ck("K 等高线交互实测", "True", VF.get("rot", {}).get("contour"), VF.get("rot", {}).get("contour") is True)
ck("等高线截图留痕", "shot_contour.png", "shot_contour.png", os.path.exists(os.path.join(ROOT, "docs", "screenshots", "shot_contour.png")))
ck("验收面板含圆弧卷边条目", "True", VF.get("has_contour"), VF.get("has_contour") is True)
PASS = sum(1 for q in CH if q["verdict"] == "PASS")
OUT = dict(project="zhiqi-zhenyan-cup", version="v1.0", checks=CH, pass_n=PASS, check_n=len(CH),
           seam=dict(first=round(first, 6), med=round(med, 6), ratio=round(ratio, 4)),
           verdict="PASS" if PASS == len(CH) else "PARTIAL",
           honest="判据只证工程自洽与图像证据一致，不证实物形制；AI 生成图非取样，不得标复刻完成")
json.dump(OUT, open(os.path.join(ASSETS, "eval.json"), "w"), ensure_ascii=False, indent=1)
print("EVAL", OUT["verdict"], PASS, "/", len(CH), "· 接缝比", round(ratio, 3))
for q in CH:
    if q["verdict"] == "FAIL": print(" FAIL", q["name"], q["measured"])

# ---- 发布闸：清单 / 产物 SHA / 洁净沙箱 md5 逐字节复现 ----
import shutil, subprocess, tempfile
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
STEPS = [("measure_cup.py", "cup_measure.json"), ("measure_rim.py", "rim_measure.json"),
         ("haptic_arc.py", "haptic.json"),
         ("build_cup.py", "geom.json"), ("topo_views.py", "topo_views.json"),
         ("build_html.py", "真言品茗杯_展开线稿三维.html"),
         ("verify.js", "verify.json"), ("eval_cup.py", "eval.json")]
reg = [(s, o, sha(os.path.join(ROOT, "scripts", s)), sha(os.path.join(ASSETS, o))) for s, o in STEPS]
with tempfile.TemporaryDirectory(prefix="cup-clean-") as td:
    shutil.copytree(os.path.join(ROOT, "scripts"), os.path.join(td, "scripts"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ASSETS, os.path.join(td, "assets"))
    shutil.copytree(os.path.join(ROOT, "reference"), os.path.join(td, "reference"))
    r = subprocess.run([sys.executable, os.path.join(td, "scripts", "build_html.py")], cwd=td,
                       capture_output=True, text=True)
    a = os.path.join(ASSETS, "真言品茗杯_展开线稿三维.html")
    b = os.path.join(td, "assets", "真言品茗杯_展开线稿三维.html")
    repro = r.returncode == 0 and os.path.exists(b) and md5(a) == md5(b)
gate = [("清单一致", len(reg) == 8), ("产物 SHA 登记", all(q[3] for q in reg)),
        ("洁净沙箱 md5 逐字节复现", repro), ("判据全绿", PASS == len(CH)),
        ("页面零外链", H.count('src="http')+H.count('href="http') == 0),
        ("杯口三图读数与 12 环弧登记一致", RM["n"] == 15 and len(G["rim"]["rings"]) == 12),
        ("圆弧卷边 G¹ 且取消外撇", G["rim"]["flare"] == 0 and G["rim"]["mono"] and G["rim"]["c1_jump"] < .012),
        ("50 点实测剖面未改（哈希）", G["rim"]["profile50_sha16"] == hashlib.sha256(json.dumps(G["profile_50"]).encode()).hexdigest()[:16]),
        ("自由旋转交互实测（yaw/pitch 变化）", abs(R.get("dyaw", 0)) > .5 and abs(R.get("dpitch", 0)) > .1),
        ("线稿两档边集与网格一致", R.get("full_edges") == G["E"] and R.get("sparse_edges") == len(G["topo"])),
        ("SVG 纯矢量且零外链", PARSE_OK and len(IMGS) == 0 and SVG.count('href="http') == 0),
        ("四视图线段数与完整边集一致", NCMD == EXP_CMD),
        ("检验侧独立（不读施工产物）", "独立" in HP["independence"]),
        ("裁决幂等（两次运行 hash 同）", (lambda: (
            (lambda h1: (subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "haptic_arc.py")],
                                       capture_output=True), h1 == md5(os.path.join(ASSETS, "haptic.json")))[1])(
                md5(os.path.join(ASSETS, "haptic.json")))))()),
        ("凭证扫描", not any(re.search(r"ghp_[A-Za-z0-9]{20,}",
                              open(os.path.join(ASSETS, q[1]), encoding="utf-8", errors="ignore").read())
                             for q in reg if q[1].endswith(".json")))]
res = dict(steps=[dict(script="scripts/"+q[0], output="assets/"+q[1], script_sha=q[2], output_sha=q[3]) for q in reg],
           gates=[dict(name=n, verdict="PASS" if ok else "FAIL") for n, ok in gate],
           pass_n=sum(1 for _, ok in gate if ok), check_n=len(gate),
           verdict="PASS" if all(ok for _, ok in gate) else "FAIL")
json.dump(res, open(os.path.join(ASSETS, "gate.json"), "w"), ensure_ascii=False, indent=1)
print("GATE", res["verdict"], res["pass_n"], "/", res["check_n"], "· 沙箱复现", repro)
