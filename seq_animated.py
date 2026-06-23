#!/usr/bin/env python3
"""
Animated OCI Poisoning sequence diagram.
Each click reveals the next step — walk through the attack live.
Output: seq_animated.pptx  (paste into thesis_presentation.pptx)
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from lxml import etree

# ── Colors ────────────────────────────────────────────────────────────────────
NAVY    = RGBColor(0x0D, 0x2F, 0x6F)
BLUE    = RGBColor(0x15, 0x65, 0xC0)
ACCENT  = RGBColor(0x00, 0xB0, 0xFF)
RED     = RGBColor(0xC6, 0x28, 0x28)
GREEN   = RGBColor(0x1B, 0x5E, 0x20)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
DARK_BG = RGBColor(0x0A, 0x1A, 0x3A)
GRAY    = RGBColor(0x55, 0x55, 0x55)
LGRAY   = RGBColor(0xCC, 0xDD, 0xEE)
DKGRAY  = RGBColor(0x37, 0x47, 0x4F)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
_P = "http://schemas.openxmlformats.org/presentationml/2006/main"

# ── Drawing primitives ────────────────────────────────────────────────────────
def bg(sl, c):
    f = sl.background.fill; f.solid(); f.fore_color.rgb = c

def rect(sl, x, y, w, h, fill=None, line=None, lw=Pt(0.75)):
    sh = sl.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    else:    sh.fill.background()
    sh.line.fill.background()
    if line: sh.line.color.rgb = line; sh.line.width = lw
    return sh

def txt(sl, text, x, y, w, h, size=10, bold=False, italic=False,
        color=GRAY, align=PP_ALIGN.CENTER, font="Calibri", wrap=True):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = wrap
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = font
    return tb

# ── Grouped animation: all shapes in one group appear on same click ───────────
def animate_groups(slide, groups, dur=350):
    groups = [[s for s in g if s is not None] for g in groups]
    groups = [g for g in groups if g]
    if not groups: return

    all_pars = ""
    ctn = 3

    for gi, group in enumerate(groups):
        outer, inner = ctn, ctn + 1
        ctn += 2
        shape_pars = ""
        for si, shape in enumerate(group):
            nt = "clickEffect" if si == 0 else "withEffect"
            a_id, d_id = ctn, ctn + 1
            ctn += 2
            shape_pars += f"""
              <p:par>
                <p:cTn id="{a_id}" presetID="10" presetClass="entr" presetSubtype="0"
                       fill="hold" grpId="{gi}" nodeType="{nt}" dur="{dur}">
                  <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                  <p:childTnLst>
                    <p:animEffect transition="in" filter="fade">
                      <p:cBhvr>
                        <p:cTn id="{d_id}" dur="{dur}"/>
                        <p:tgtEl><p:spTgt spid="{shape.shape_id}"/></p:tgtEl>
                      </p:cBhvr>
                    </p:animEffect>
                  </p:childTnLst>
                </p:cTn>
              </p:par>"""
        all_pars += f"""
        <p:par>
          <p:cTn id="{outer}" fill="hold">
            <p:stCondLst>
              <p:cond evt="onBegin" delay="indefinite"><p:tn><p:sldTgt/></p:tn></p:cond>
            </p:stCondLst>
            <p:childTnLst><p:par>
              <p:cTn id="{inner}" fill="hold">
                <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                <p:childTnLst>{shape_pars}</p:childTnLst>
              </p:cTn>
            </p:par></p:childTnLst>
          </p:cTn>
        </p:par>"""

    xml = f"""<p:timing xmlns:p="{_P}">
  <p:tnLst><p:par>
    <p:cTn id="1" dur="indefinite" restart="whenNotActive" nodeType="tmRoot">
      <p:childTnLst>
        <p:seq concurrent="1" nextAc="seek">
          <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
            <p:childTnLst>{all_pars}</p:childTnLst>
          </p:cTn>
          <p:prevCondLst>
            <p:cond evt="onBegin" delay="0"><p:tn><p:sldTgt/></p:tn></p:cond>
          </p:prevCondLst>
        </p:seq>
      </p:childTnLst>
    </p:cTn>
  </p:par></p:tnLst>
</p:timing>"""
    slide._element.append(etree.fromstring(xml))

# ── Arrow helpers ──────────────────────────────────────────────────────────────
def rarrow(sl, x1, y, x2, color, lbl='', above=True, sz=9.5, dashed=False):
    """Right-pointing arrow from x1 → x2."""
    w = x2 - x1
    ln = rect(sl, x1, y - 0.022, w - 0.11, 0.044, fill=color)
    hd = txt(sl, '▶', x2 - 0.17, y - 0.15, 0.22, 0.30, size=10.5,
             bold=True, color=color)
    shapes = [ln, hd]
    if lbl:
        ly = y - 0.33 if above else y + 0.06
        shapes.append(txt(sl, lbl, x1, ly, w, 0.30, size=sz, color=color,
                          bold=(color == RED), italic=(color == GRAY)))
    return shapes

def larrow(sl, x1, y, x2, color, lbl='', above=True, sz=9.5):
    """Left-pointing arrow: head at x1, tail at x2 (x1 < x2)."""
    w = x2 - x1
    hd = txt(sl, '◀', x1 - 0.05, y - 0.15, 0.22, 0.30, size=10.5,
             bold=True, color=color)
    ln = rect(sl, x1 + 0.14, y - 0.022, w - 0.14, 0.044, fill=color)
    shapes = [hd, ln]
    if lbl:
        ly = y - 0.33 if above else y + 0.06
        shapes.append(txt(sl, lbl, x1, ly, w, 0.30, size=sz, color=color,
                          bold=(color == RED), italic=(color == GRAY)))
    return shapes

def notebox(sl, label, x, y, w, fill, tc=WHITE, sz=9.5):
    b = rect(sl, x, y, w, 0.40, fill=fill, line=WHITE, lw=Pt(0.8))
    t = txt(sl, label, x + 0.08, y + 0.08, w - 0.16, 0.28,
            size=sz, bold=True, color=tc)
    return [b, t]

def divider(sl, y, color, label):
    ln = rect(sl, 0.35, y, 12.63, 0.05, fill=color)
    lb = txt(sl, label, 0.35, y + 0.07, 12.63, 0.28,
             size=10.5, bold=True, color=color, italic=False)
    return [ln, lb]

# ══════════════════════════════════════════════════════════════════════════════
# Slide
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)

# Header
rect(s, 0, 0, 13.33, 1.05, fill=NAVY)
rect(s, 0, 1.05, 13.33, 0.06, fill=ACCENT)
txt(s, "OCI Poisoning — Step-by-Step Attack Sequence",
    0.32, 0.08, 11.5, 0.58, size=26, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
txt(s, "From normal UE connectivity  →  forged OCI injection  →  complete slice denial",
    0.32, 0.66, 12.5, 0.32, size=12, color=ACCENT, italic=True, align=PP_ALIGN.LEFT)

# ── Entity positions (5 entities, no gNB — attack is at core layer) ───────────
#   UE      AMF      SMF-A    SMF-B     NRF
CX = dict(UE=0.95, AMF=3.60, SMA=6.35, SMB=9.00, NRF=11.55)
EW = 1.40   # entity box width
EH = 0.50   # entity box height
EY = 1.22   # entity box top y

# Helper: box left/right edges
L = lambda k: CX[k] - EW/2
R = lambda k: CX[k] + EW/2

ent_style = {
    'UE':  (DKGRAY, WHITE,  "UE"),
    'AMF': (NAVY,   WHITE,  "AMF  (shared)"),
    'SMA': (BLUE,   WHITE,  "SMF-A  ✓"),
    'SMB': (RED,    WHITE,  "SMF-B  ⚠"),
    'NRF': (GREEN,  WHITE,  "NRF  ★"),
}

# Draw entity boxes and lifelines — always visible (not animated)
LL_BOT = 7.12
for key, (fill, tc, label) in ent_style.items():
    cx = CX[key]
    rect(s, cx - EW/2, EY, EW, EH, fill=fill)
    txt(s, label, cx - EW/2, EY + 0.09, EW, EH - 0.12,
        size=11.5, bold=True, color=tc)
    # lifeline
    lc = (RGBColor(0xFF, 0x99, 0x99) if fill == RED else
          RGBColor(0x66, 0xBB, 0x66) if fill == GREEN else LGRAY)
    rect(s, cx - 0.02, EY + EH, 0.04, LL_BOT - (EY + EH), fill=lc)

# ── Phase labels (static, always shown) ──────────────────────────────────────
# ── Animation groups  (each group = one click) ────────────────────────────────
G = []   # list of groups

# Click 1 — Phase ① label
G.append([
    txt(s, "①  Normal flow — UE registers successfully on Slice A",
        0.35, 1.85, 12.6, 0.28, size=11, bold=True, color=BLUE,
        align=PP_ALIGN.LEFT)
])

# Click 2 — UE → AMF: Registration Request
G.append(
    rarrow(s, R('UE'), 2.28, L('AMF'), BLUE, "Registration Request", sz=9.5)
)

# Click 3 — AMF ↔ NRF: NF Discovery (find SMF-A)
G.append(
    rarrow(s, R('AMF'), 2.62, L('NRF'), GRAY, "NF Discovery  (find SMF-A)", sz=9) +
    larrow(s, R('AMF'), 2.62, L('NRF'), GRAY, "SMF-A profile ↩", above=False, sz=9)
)

# Click 4 — AMF → SMF-A: PDU Session Create
G.append(
    rarrow(s, R('AMF'), 3.05, L('SMA'), BLUE, "PDU Session Create  (Slice A, SD=000001)", sz=9.5)
)

# Click 5 — SMF-A → AMF: 200 OK + AMF → UE: Session Accept
G.append(
    larrow(s, R('AMF'), 3.42, L('SMA'), BLUE, "200 OK — session established") +
    larrow(s, L('UE')+0.05, 3.78, R('UE')+1.20, GREEN,
           "PDU Session Accept  ✓   UE Connected", sz=10.5)
)

# Click 6 — Attack divider
G.append(divider(s, 4.18, RED,
    "⚠   Attack begins — SMF-B sends FORGED OCI for Slice A   ⚠"))

# Click 7 — SMF-B → AMF: Forged OCI (big red arrow)
G.append(
    larrow(s, R('AMF'), 4.68, L('SMB'), RED,
           "HTTP 200  +  3gpp-Sbi-Oci: max-rr=0,  s-nssai={sst:1, sd:000001}", sz=9.5)
)

# Click 8 — AMF stores OCI
G.append(
    notebox(s, "AMF stores OCI :  max-rr = 0  for Slice A  (no signature check!)",
            L('AMF') - 0.1, 5.02, EW * 2.0, RED, tc=WHITE, sz=9.5)
)

# Click 9 — Phase ② divider
G.append(divider(s, 5.52, NAVY,
    "②  New UE tries to register on Slice A — throttle state fires"))

# Click 10 — New UE → AMF
G.append(
    rarrow(s, R('UE'), 5.92, L('AMF'), GRAY,
           "New Registration Request  +  PDU Session Create", sz=9.5)
)

# Click 11 — AMF rejects before forwarding
G.append(
    notebox(s, "AMF: max-rr = 0  →  reject without forwarding to SMF-A",
            L('AMF') - 0.1, 6.28, EW * 2.0, RED, tc=WHITE, sz=9.5)
)

# Click 12 — 5GSM Cause #92 back to UE
G.append(
    larrow(s, L('UE') + 0.05, 6.72, R('UE') + 1.20, RED,
           "5GSM Cause #92 :  INSUFFICIENT_USER_PLANE_RESOURCES   ✗", sz=10)
)

animate_groups(s, G)

out = "/home/akansha/open5gs/seq_animated.pptx"
prs.save(out)
print(f"Saved: {out}")
print(f"Total animation clicks: {len(G)}")
print("Click order:")
labels = [
    "Phase ① label",
    "UE → AMF: Registration Request",
    "AMF ↔ NRF: NF Discovery + SMF-A profile",
    "AMF → SMF-A: PDU Session Create",
    "200 OK + PDU Session Accept ✓",
    "⚠ Attack divider",
    "SMF-B → AMF: FORGED OCI (red arrow)",
    "AMF stores OCI box (red note)",
    "Phase ② divider",
    "New UE → AMF",
    "AMF rejects (red note)",
    "5GSM Cause #92 → UE ✗",
]
for i, l in enumerate(labels, 1):
    print(f"  Click {i:2d}: {l}")
