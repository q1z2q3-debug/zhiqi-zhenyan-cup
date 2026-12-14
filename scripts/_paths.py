import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
REF = os.path.join(ROOT, "reference")
DOCS = os.path.join(ROOT, "docs")
SHOTS = os.path.join(DOCS, "screenshots")
ARCHIVE = os.path.join(ROOT, "archive")
for p in (ASSETS, DOCS, SHOTS, ARCHIVE):
    os.makedirs(p, exist_ok=True)
FONT = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
def font_path():
    return FONT if os.path.exists(FONT) else "/usr/share/fonts/truetype/wqy-microhei.ttc"
