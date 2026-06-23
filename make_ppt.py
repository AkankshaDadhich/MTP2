#!/usr/bin/env python3
"""
Thesis Final Presentation — OCI Poisoning in 5G Core
Akanksha Dadhich | IIT Bombay | 2026
32 slides | 25 minutes | fade animations | large screenshots
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from lxml import etree

# ── Colours ───────────────────────────────────────────────────────────────────
NAVY    = RGBColor(0x0D, 0x2F, 0x6F)
BLUE    = RGBColor(0x15, 0x65, 0xC0)
ACCENT  = RGBColor(0x00, 0xB0, 0xFF)
RED     = RGBColor(0xC6, 0x28, 0x28)
GREEN   = RGBColor(0x1B, 0x5E, 0x20)
ORANGE  = RGBColor(0xE6, 0x51, 0x00)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT   = RGBColor(0xE3, 0xF2, 0xFD)
DARK_BG = RGBColor(0x0A, 0x1A, 0x3A)
GRAY    = RGBColor(0x44, 0x44, 0x44)
LGRAY   = RGBColor(0xF4, 0xF4, 0xF4)
YELLOW  = RGBColor(0xFF, 0xF9, 0xC4)

SS  = "/home/akansha/open5gs/ss/"
IMG = "/home/akansha/open5gs/"
DOC = "/home/akansha/open5gs/docs/assets/images/"

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

# ── Animation helper ──────────────────────────────────────────────────────────
_P = "http://schemas.openxmlformats.org/presentationml/2006/main"

def animate(slide, shapes, dur=500):
    """Inject fade-in-on-click animations for a list of shapes."""
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return
    ids = [s.shape_id for s in shapes]
    pars = ""
    for i, sp_id in enumerate(ids):
        b = 3 + i * 4          # base id for this group
        pars += f"""<p:par xmlns:p="{_P}">
  <p:cTn id="{b}" fill="hold">
    <p:stCondLst>
      <p:cond evt="onBegin" delay="indefinite"><p:tn><p:sldTgt/></p:tn></p:cond>
    </p:stCondLst>
    <p:childTnLst>
      <p:par>
        <p:cTn id="{b+1}" fill="hold">
          <p:stCondLst><p:cond delay="0"/></p:stCondLst>
          <p:childTnLst>
            <p:par>
              <p:cTn id="{b+2}" presetID="10" presetClass="entr" presetSubtype="0"
                     fill="hold" grpId="{i}" nodeType="clickEffect" dur="{dur}">
                <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                <p:childTnLst>
                  <p:animEffect transition="in" filter="fade">
                    <p:cBhvr>
                      <p:cTn id="{b+3}" dur="{dur}"/>
                      <p:tgtEl><p:spTgt spid="{sp_id}"/></p:tgtEl>
                    </p:cBhvr>
                  </p:animEffect>
                </p:childTnLst>
              </p:cTn>
            </p:par>
          </p:childTnLst>
        </p:cTn>
      </p:par>
    </p:childTnLst>
  </p:cTn>
</p:par>"""

    xml = f"""<p:timing xmlns:p="{_P}">
  <p:tnLst>
    <p:par>
      <p:cTn id="1" dur="indefinite" restart="whenNotActive" nodeType="tmRoot">
        <p:childTnLst>
          <p:seq concurrent="1" nextAc="seek">
            <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
              <p:childTnLst>{pars}</p:childTnLst>
            </p:cTn>
            <p:prevCondLst>
              <p:cond evt="onBegin" delay="0"><p:tn><p:sldTgt/></p:tn></p:cond>
            </p:prevCondLst>
          </p:seq>
        </p:childTnLst>
      </p:cTn>
    </p:par>
  </p:tnLst>
</p:timing>"""
    slide._element.append(etree.fromstring(xml))

# ── Drawing primitives ─────────────────────────────────────────────────────────
def bg(slide, color):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color

def rect(slide, x, y, w, h, fill=None, line=None, lw=Pt(0.75)):
    sh = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid() if fill else sh.fill.background()
    if fill: sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    if line: sh.line.color.rgb = line; sh.line.width = lw
    return sh

def txt(slide, text, x, y, w, h, size=14, bold=False, italic=False,
        color=WHITE, align=PP_ALIGN.LEFT, font="Calibri"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = font
    return tb

def img(slide, path, x, y, w, h=None):
    if h: return slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    else: return slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w))

def hdr(slide, title, sub=None):
    rect(slide, 0, 0, 13.33, 1.05, fill=NAVY)
    rect(slide, 0, 1.05, 13.33, 0.06, fill=ACCENT)
    t = txt(slide, title, 0.32, 0.08, 11, 0.6, size=26, bold=True, color=WHITE)
    if sub:
        s = txt(slide, sub, 0.32, 0.65, 12.5, 0.35, size=12, color=ACCENT, italic=True)
    return t

def tag(slide, label, x, y, w=1.6, h=0.32, fill=BLUE, sz=11):
    r = rect(slide, x, y, w, h, fill=fill)
    t = txt(slide, label, x, y, w, h, size=sz, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    return r, t

def card(slide, title, items, x, y, w, h,
         bg_c=LGRAY, title_c=NAVY, item_c=GRAY, sz=13, tsz=15, marker="▸"):
    b = rect(slide, x, y, w, h, fill=bg_c, line=RGBColor(0xCC,0xCC,0xCC), lw=Pt(0.5))
    cy = y + 0.14
    if title:
        t = txt(slide, title, x+0.15, cy, w-0.3, 0.36, size=tsz, bold=True, color=title_c)
        cy += 0.39
    for it in items:
        txt(slide, f"{marker}  {it}", x+0.15, cy, w-0.3, 0.37, size=sz, color=item_c)
        cy += 0.39
    return b

def codebox(slide, code, x, y, w, h, title=None):
    b = rect(slide, x, y, w, h, fill=DARK_BG, line=ACCENT, lw=Pt(1))
    if title:
        rect(slide, x, y, w, 0.3, fill=NAVY)
        txt(slide, title, x+0.12, y+0.03, w-0.2, 0.27, size=10, bold=True, color=ACCENT, font="Consolas")
        y += 0.32; h -= 0.32
    txt(slide, code, x+0.14, y+0.05, w-0.28, h-0.1, size=10.5, color=WHITE, font="Consolas")
    return b

def ss_bar(slide, label, x, y, w, fill=NAVY):
    b = rect(slide, x, y, w, 0.3, fill=fill)
    t = txt(slide, label, x+0.1, y+0.03, w-0.2, 0.26, size=10.5, bold=True, color=WHITE, font="Consolas")
    return b, t

def step_row(slide, num, label, desc, y, col=NAVY):
    rect(slide, 0.32, y, 1.0, 0.56, fill=col)
    txt(slide, num, 0.32, y+0.1, 1.0, 0.36, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    b = rect(slide, 1.38, y, 11.6, 0.56, fill=LGRAY, line=RGBColor(0xCC,0xCC,0xCC), lw=Pt(0.4))
    txt(slide, f"{label}  —  {desc}", 1.55, y+0.1, 11.35, 0.38, size=13, color=GRAY)
    return b

# ══════════════════════════════════════════════════════════════════════════════
# S1 — Title
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 0.42, 7.5, fill=NAVY)
rect(s, 0.42, 0, 0.07, 7.5, fill=ACCENT)

t1 = txt(s, "Cross-Slice OCI Poisoning", 0.78, 1.0, 12, 0.85, size=40, bold=True, color=WHITE)
t2 = txt(s, "in 5G Core Network", 0.78, 1.85, 12, 0.72, size=32, bold=True, color=ACCENT)
t3 = txt(s, "Attack  ·  Oracle Bypass  ·  ECDSA Defense  ·  Evaluation",
         0.78, 2.65, 12, 0.45, size=18, color=RGBColor(0xBB,0xDE,0xFF), font="Calibri Light")
rect(s, 0.78, 3.22, 10.5, 0.05, fill=ACCENT)
t4 = txt(s, "Akanksha Dadhich", 0.78, 3.38, 10, 0.4, size=19, bold=True, color=WHITE)
t5 = txt(s, "M.Tech Thesis II  |  ISRDC Lab, Dept. of CSE  |  IIT Bombay",
         0.78, 3.78, 11, 0.32, size=13, color=RGBColor(0xAA,0xCC,0xFF))
t6 = txt(s, "Guide: Prof. Virendra Singh       Mentor: Prof. Sarath Babu",
         0.78, 4.1, 11, 0.32, size=12, color=RGBColor(0x88,0xAA,0xDD))

labels = [("5G Security",BLUE),("Network Slicing",BLUE),("ECDSA Defense",GREEN),
          ("Open5GS",NAVY),("Live Demo",RED)]
tags = []
for i,(lab,col) in enumerate(labels):
    r,t = tag(s, lab, 0.78+i*2.1, 5.05, 1.95, 0.37, fill=col, sz=12)
    tags.append(t)
txt(s, "IIT Bombay  |  2025–2026", 0.78, 6.85, 6, 0.3, size=11, color=RGBColor(0x44,0x66,0x88))
animate(s, [t2, t3, t4, t5, t6] + tags)

# ══════════════════════════════════════════════════════════════════════════════
# S2 — Outline
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Presentation Outline", "25 minutes  |  32 slides")

agenda = [
    ("01","5G Background & Motivation",     "OCI mechanism · authentication gap"),
    ("02","OCI Poisoning Attack",            "Stage 1 — 100% slice disruption, live demo"),
    ("03","Oracle Defense & Bypass",         "Stage 2 — NRF profile poisoning bypass"),
    ("04","ECDSA Scope-Token Defense",       "Stage 4 — cryptographic authorization"),
    ("05","Implementation",                  "NRF · SMF · AMF changes  |  micro-ecc secp256r1"),
    ("06","Evaluation & Results",            "286 samples · latency · bytes · no side-channel"),
    ("07","Open5GS Expiry Bug Fix",          "Independent finding during experiments"),
    ("08","Conclusions & Future Work",       ""),
]
rows = []
for i,(num,title,sub) in enumerate(agenda):
    ry = 1.32 + i*0.75
    fill_c = LIGHT if i%2==0 else WHITE
    b = rect(s, 0.32, ry, 12.68, 0.68, fill=fill_c, line=RGBColor(0xCC,0xDD,0xFF), lw=Pt(0.4))
    rect(s, 0.32, ry, 0.58, 0.68, fill=NAVY)
    txt(s, num, 0.32, ry+0.14, 0.58, 0.38, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    t1 = txt(s, title, 1.04, ry+0.08, 8, 0.3, size=15, bold=True, color=NAVY)
    if sub:
        t2 = txt(s, sub, 1.04, ry+0.4, 11, 0.24, size=11, color=GRAY, italic=True)
    rows.append(b)
animate(s, rows)

# ══════════════════════════════════════════════════════════════════════════════
# S3 — 5G SA Architecture (custom drawn, no 4G clutter)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "5G Service-Based Architecture — Our Testbed",
    "Open5GS v2.7.6  |  5G SA (Standalone)  |  All NFs as separate processes on Ubuntu 22.04")

DKGRAY = RGBColor(0x37, 0x47, 0x4F)

def nfbox(sl, label, sub, x, y, w, h, fill, tc=WHITE, sz=12, ssz=9.5):
    rect(sl, x, y, w, h, fill=fill, line=RGBColor(0xFF,0xFF,0xFF), lw=Pt(0.5))
    if sub:
        txt(sl, label, x, y+0.05, w, 0.28, size=sz, bold=True, color=tc, align=PP_ALIGN.CENTER)
        txt(sl, sub,   x, y+0.31, w, 0.26, size=ssz, color=tc, align=PP_ALIGN.CENTER, italic=True)
    else:
        txt(sl, label, x, y+0.1, w, h-0.12, size=sz, bold=True, color=tc, align=PP_ALIGN.CENTER)

def hl(sl, x, y, w, c=ACCENT): rect(sl, x, y, w, 0.07, fill=c)
def vl(sl, x, y, h, c=ACCENT): rect(sl, x, y, 0.06, h, fill=c)

# ── SBI bus ──────────────────────────────────────────────────────────────────
bus_y = 2.12
hl(s, 0.45, bus_y, 8.35, c=ACCENT)
txt(s, "Service-Based Interface  (HTTP/2 REST)", 2.2, bus_y-0.22, 5.5, 0.21,
    size=9.5, color=ACCENT, align=PP_ALIGN.CENTER, italic=True)

# ── NRF ──────────────────────────────────────────────────────────────────────
nrf_x, nrf_y, nrf_w, nrf_h = 0.48, 1.36, 2.1, 0.68
nfbox(s, "NRF  ★", "ECDSA Token Issuer", nrf_x, nrf_y, nrf_w, nrf_h, fill=GREEN, sz=13)
nrf_cx = nrf_x + nrf_w/2
vl(s, nrf_cx-0.03, nrf_y+nrf_h, bus_y-(nrf_y+nrf_h), c=GREEN)

# ── Supporting NFs (UDM, AUSF, PCF) ─────────────────────────────────────────
for nx, lbl in [(5.25, "UDM"), (6.45, "AUSF"), (7.65, "PCF")]:
    nfbox(s, lbl, None, nx, 1.46, 1.05, 0.58, fill=DKGRAY, sz=11.5)
    vl(s, nx+0.475, 1.46+0.58, bus_y-(1.46+0.58), c=DKGRAY)

# ── AMF ──────────────────────────────────────────────────────────────────────
amf_x, amf_y, amf_w, amf_h = 2.82, 2.42, 2.9, 0.72
nfbox(s, "AMF", "Shared  |  Verifies Scope-Token", amf_x, amf_y, amf_w, amf_h, fill=NAVY, sz=13)
amf_cx  = amf_x + amf_w/2    # 4.27
amf_bot = amf_y + amf_h      # 3.14
vl(s, amf_cx-0.03, bus_y+0.07, amf_y-(bus_y+0.07), c=NAVY)

# ── SMF-A & SMF-B ────────────────────────────────────────────────────────────
smfa_x, smfa_y, smfa_w, smfa_h = 0.48, 3.88, 2.55, 0.70
nfbox(s, "SMF-A  ✓", "SD=000001  |  Legitimate", smfa_x, smfa_y, smfa_w, smfa_h, fill=BLUE, sz=12)
smfa_cx = smfa_x + smfa_w/2  # 1.755

smfb_x, smfb_y, smfb_w, smfb_h = 4.85, 3.88, 2.65, 0.70
nfbox(s, "SMF-B  ⚠", "SD=000002  |  ROGUE", smfb_x, smfb_y, smfb_w, smfb_h, fill=RED, sz=12)
smfb_cx = smfb_x + smfb_w/2  # 6.175

# AMF → SMF-A and AMF → SMF-B  (N11, T-junction)
jy = 3.62
vl(s, amf_cx-0.03, amf_bot, jy-amf_bot)            # AMF down to junction
hl(s, smfa_cx, jy, smfb_cx - smfa_cx)              # horiz spanning both
vl(s, smfa_cx-0.03, jy+0.07, smfa_y-(jy+0.07))    # down to SMF-A
vl(s, smfb_cx-0.03, jy+0.07, smfb_y-(jy+0.07))    # down to SMF-B
txt(s, "N11", smfa_cx+0.08, jy+0.08, 0.5, 0.2, size=9, color=GRAY, italic=True)
txt(s, "N11", smfb_cx+0.08, jy+0.08, 0.5, 0.2, size=9, color=GRAY, italic=True)

# ── Attack path: SMF-B → AMF (red, goes right side) ─────────────────────────
atk_x   = smfb_x + smfb_w + 0.12   # 7.62  (right of SMF-B)
atk_y   = amf_y + amf_h/2 - 0.03   # 2.745 (AMF mid)
amf_rx  = amf_x + amf_w             # 5.72  (AMF right edge)
smfb_my = smfb_y + smfb_h/2 - 0.03 # 4.225 (SMF-B mid)

hl(s, amf_rx, atk_y,  atk_x - amf_rx, c=RED)         # horiz AMF-right → right rail
vl(s, atk_x-0.03, atk_y+0.07, smfb_my - atk_y, c=RED)# vert down to SMF-B level
hl(s, smfb_x+smfb_w, smfb_my, atk_x-(smfb_x+smfb_w)+0.06, c=RED)  # connect to SMF-B
txt(s, "⚠ Forged OCI\n(HTTP response)", atk_x+0.08, atk_y+0.25, 1.3, 0.55,
    size=9.5, bold=True, color=RED)

# ── UPF ──────────────────────────────────────────────────────────────────────
upf_x, upf_y, upf_w, upf_h = 0.48, 5.06, 1.85, 0.56
nfbox(s, "UPF", None, upf_x, upf_y, upf_w, upf_h, fill=DKGRAY, sz=12)
upf_cx = upf_x + upf_w/2
vl(s, smfa_cx-0.03, smfa_y+smfa_h, upf_y-(smfa_y+smfa_h), c=BLUE)
txt(s, "N4", smfa_cx+0.08, smfa_y+smfa_h+0.08, 0.4, 0.2, size=9, color=GRAY, italic=True)

# ── gNB ──────────────────────────────────────────────────────────────────────
gnb_x, gnb_y, gnb_w, gnb_h = 0.48, 5.84, 2.55, 0.56
nfbox(s, "gNB  (UERANSIM)", None, gnb_x, gnb_y, gnb_w, gnb_h, fill=DARK_BG, sz=12)
gnb_cx = gnb_x + gnb_w/2
vl(s, upf_cx-0.03, upf_y+upf_h, gnb_y-(upf_y+upf_h), c=DKGRAY)
txt(s, "N3", upf_cx+0.08, upf_y+upf_h+0.05, 0.4, 0.2, size=9, color=GRAY, italic=True)

# AMF ↔ gNB  (N1/N2 control plane, dashed label only)
txt(s, "N1/N2 ↕", gnb_x+gnb_w+0.08, gnb_y+0.15, 0.8, 0.25, size=9, color=NAVY, italic=True)

# ── UE ───────────────────────────────────────────────────────────────────────
ue_x, ue_y, ue_w, ue_h = 0.48, 6.60, 2.55, 0.52
nfbox(s, "UE  (UERANSIM)", None, ue_x, ue_y, ue_w, ue_h, fill=DARK_BG, sz=12)
ue_cx = ue_x + ue_w/2
vl(s, ue_cx-0.03, gnb_y+gnb_h, ue_y-(gnb_y+gnb_h), c=DARK_BG)
txt(s, "NAS/RRC", ue_cx+0.08, gnb_y+gnb_h+0.04, 0.8, 0.2, size=9, color=GRAY, italic=True)

# ── Right card ───────────────────────────────────────────────────────────────
cb = card(s, "Our Testbed NFs",
      ["NRF — Service registry + ECDSA token issuer",
       "AMF — Shared across both slices",
       "SMF-A — Slice A (SD=000001) legitimate",
       "SMF-B — Slice B (SD=000002) rogue",
       "UDM · AUSF · PCF — supporting NFs",
       "UERANSIM — gNB + UE simulator"],
      x=9.15, y=1.22, w=3.88, h=4.8,
      bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=12.5)
animate(s, [cb])

# ══════════════════════════════════════════════════════════════════════════════
# S4 — Network Slicing Setup
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Network Slicing — Two Slices, Shared AMF",
    "S-NSSAI = SST + SD  |  AMF and NRF shared  |  each slice has its own SMF")

sub_img = img(s, DOC+"subscriber_info_with_two_slice.png", x=0.32, y=1.22, w=7.2, h=5.3)

cb1 = card(s, "What is S-NSSAI?",
       ["SST = Slice/Service Type (e.g. 1 = eMBB)",
        "SD = 3-byte Slice Differentiator (000001)",
        "Together they uniquely identify a slice",
        "Subscriber subscribed to specific slices"],
       x=7.75, y=1.22, w=5.28, h=2.55,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=12.5)

cb2 = card(s, "Our Two Slices",
       ["Slice A: SST=1, SD=000001 → SMF-A",
        "Slice B: SST=1, SD=000002 → SMF-B",
        "AMF and NRF: shared by both",
        "OAuth 2.0 protects REQUEST only"],
       x=7.75, y=3.97, w=5.28, h=2.55,
       bg_c=RGBColor(0xFF,0xF3,0xE0), title_c=ORANGE, item_c=GRAY, sz=12.5)
animate(s, [sub_img, cb1, cb2])

# ══════════════════════════════════════════════════════════════════════════════
# S5 — OCI Mechanism
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Overload Control Information (OCI) — 3GPP TS 29.500",
    "How an SMF signals congestion to the AMF via HTTP response header")

cb1 = card(s, "What OCI does",
       ["SMF sends HTTP 503 to AMF when congested",
        "AMF reads OCI header, stores throttle state",
        "All matching PDU session requests rejected",
        "State persists for Period-of-Validity seconds",
        "Legitimate purpose: protect SMF from overload"],
       x=0.32, y=1.22, w=5.8, h=3.2,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY)

cb2 = card(s, "OCI Header Fields",
       ["Overload-Reduction-Metric: 0–100%",
        "Period-of-Validity: duration in seconds",
        "S-NSSAI: which slice this OCI targets",
        "NF-Instance: UUID of reporting SMF"],
       x=6.38, y=1.22, w=6.62, h=3.2,
       bg_c=RGBColor(0xFF,0xF3,0xE0), title_c=ORANGE, item_c=GRAY)

cb3 = codebox(s,
    '/* AMF stores throttle — no authentication */\n'
    'snprintf(key, sizeof(key), "%u:%06x:%s",\n'
    '         oci_sst, oci_sd, oci_dnn);\n'
    'copy = ogs_memdup(response->overload_info,\n'
    '                  sizeof(amf_overload_info_t));\n'
    'ogs_hash_set(amf_self()->overload_peers,\n'
    '             key, OGS_HASH_KEY_STRING, copy);\n'
    '// ← stores ANY OCI received, no questions asked',
    x=0.32, y=4.6, w=7.8, h=2.18, title="src/amf/sbi-path.c — baseline Open5GS")

gap = rect(s, 8.35, 4.6, 4.65, 2.18, fill=RGBColor(0xFF,0xEB,0xEE),
           line=RED, lw=Pt(1.5))
txt(s, "⚠  The Gap", 8.55, 4.65, 4.3, 0.3, size=14, bold=True, color=RED)
txt(s,
    "OAuth tokens protect the\nREQUEST direction only.\n\n"
    "OCI is in the RESPONSE.\nNo token. No check.\nAMF trusts it blindly.",
    8.55, 5.0, 4.3, 1.7, size=14, color=RED)
animate(s, [cb1, cb2, cb3, gap])

# ══════════════════════════════════════════════════════════════════════════════
# S6 — Attack Threat Model
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "OCI Poisoning — Threat Model",
    "Who is the attacker, what do they have, what do they want")

cb1 = card(s, "Attacker (SMF-B)",
       ["Registered with NRF for Slice B (SD=000002)",
        "Assigned legitimate NF-Instance UUID",
        "Can craft any HTTP response headers",
        "Goal: deny service to Slice A (SD=000001)",
        "Does NOT need any special network access"],
       x=0.32, y=1.22, w=6.1, h=3.3,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY)

cb2 = card(s, "Why This Works",
       ["AMF accepts OCI from ANY registered NF",
        "S-NSSAI in OCI is self-declared by sender",
        "No cross-check: sender vs claimed slice",
        "No authentication on HTTP response headers",
        "Exactly 1 HTTP response → entire slice down"],
       x=6.62, y=1.22, w=6.38, h=3.3,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY)

cb3 = card(s, "Why It Is Dangerous",
       ["No anomalous traffic — looks like legitimate overload",
        "Targeted: only victim slice affected",
        "Slice B (attacker's slice) works normally",
        "Attack is invisible to standard monitoring"],
       x=0.32, y=4.72, w=12.68, h=2.08,
       bg_c=RGBColor(0xFF,0xF3,0xE0), title_c=ORANGE, item_c=GRAY)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S7 — Attack Steps
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "OCI Poisoning — Attack Steps",
    "Stage 1: No defense  |  One forged HTTP header blocks entire slice")

rows = []
for col, num, lbl, desc, ry in [
    (NAVY,   "Step 1", "UE registers normally",         "Slice A (SD=000001) via SMF-A — works fine",         1.22),
    (ORANGE, "Step 2", "SMF-B crafts forged HTTP 503",  "ORM=100%  |  S-NSSAI=000001  |  PoV=300s",           1.88),
    (RED,    "Step 3", "AMF stores throttle state",      "Key: 1:000001:internet  |  no verification performed",2.54),
    (RED,    "Step 4", "All Slice-A UEs rejected",       "NAS reject message for every PDU session request",    3.2),
]:
    rows.append(step_row(s, num, lbl, desc, ry, col=col))

cb = codebox(s,
    '3gpp-Sbi-Oci:\n'
    '  Overload-Reduction-Metric: 100%;\n'
    '  Period-of-Validity: 300;\n'
    '  nssai: {"sst": 1, "sd": "000001"};  ← VICTIM Slice A (SMF-B does not serve this!)\n'
    '  NF-Instance: <SMF-B-UUID>;           ← Rogue SMF-B',
    x=0.32, y=3.95, w=12.68, h=1.65,
    title="Forged OCI Header sent by SMF-B → AMF")

b1 = card(s, None, ["100% PDU session rejection confirmed on testbed",
                     "Slice B (SMF-B's own slice) completely unaffected",
                     "No packet flooding, no traffic anomaly"],
          x=0.32, y=5.78, w=12.68, h=1.5,
          bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=RED,
          sz=13, marker="✗")
animate(s, rows + [cb, b1])

# ══════════════════════════════════════════════════════════════════════════════
# S8 — Demo: UERANSIM UE Registration (screenshot)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 13.33, 0.7, fill=NAVY)
rect(s, 0, 0.7, 13.33, 0.05, fill=ACCENT)
txt(s, "Demo — UE Registers Successfully on Slice A  (before attack)",
    0.32, 0.06, 12, 0.55, size=22, bold=True, color=WHITE)

bar, _ = ss_bar(s, "UERANSIM log: UE registration on Slice A (SD=000001) — PDU session established", 0.32, 0.85, 12.68, fill=GREEN)
ss = img(s, SS+"stage1_attack.png", x=0.32, y=1.15, w=12.68, h=5.7)

t1 = txt(s, "✓  UE attached and PDU session UP on Slice A", 0.45, 6.92, 8, 0.35,
    size=13, bold=True, color=GREEN)
animate(s, [ss, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S9 — Demo: AMF Rejection (screenshot)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 13.33, 0.7, fill=RGBColor(0x5C,0x0A,0x0A))
rect(s, 0, 0.7, 13.33, 0.05, fill=RED)
txt(s, "Demo — After Attack: AMF Stores OCI, All UEs Rejected",
    0.32, 0.06, 12, 0.55, size=22, bold=True, color=WHITE)

bar, _ = ss_bar(s, "AMF log: OCI stored → throttle key 1:000001:internet → PDU session REJECTED", 0.32, 0.85, 12.68, fill=RED)
ss = img(s, SS+"stage1_rejected_Ss.png", x=0.32, y=1.15, w=12.68, h=5.7)

t1 = txt(s, "✗  Attack confirmed: 100% rejection for Slice A  |  Slice B unaffected",
    0.45, 6.92, 11, 0.35, size=13, bold=True, color=RED)
animate(s, [ss, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S10 — Oracle Defense: What It Does
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Stage 2: Oracle Defense (WO 2023/038756 A1)",
    "Implemented as ORACLE_DEFENSE_ENABLED in src/amf/sbi-path.c")

cb1 = card(s, "How It Works",
       ["Before storing OCI, AMF fetches sender's NRF profile",
        "Checks: is OCI S-NSSAI listed in smfInfo.sNssaiSmfInfoList?",
        "If NOT in profile → cross-slice forgery → OCI discarded",
        "Blocks the vanilla OCI Poisoning attack ✓"],
       x=0.32, y=1.22, w=6.2, h=2.8,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY)

cb2 = codebox(s,
    'smf_inst = ogs_sbi_nf_instance_find(\n'
    '               response->nf_instance_id);\n\n'
    'ogs_list_for_each(\n'
    '    &smf_inst->nf_info_list, nf_info) {\n'
    '    if (ogs_sbi_check_smf_info_slice(\n'
    '            &nf_info->smf, &oci_nssai, dnn))\n'
    '        slice_owned = true;\n'
    '}\n'
    'if (!slice_owned) goto amf_skip_oci;',
    x=6.72, y=1.22, w=6.28, h=2.8,
    title="src/amf/sbi-path.c — ORACLE_DEFENSE_ENABLED")

cb3 = card(s, "The Problem",
       ["NRF profile is SELF-REPORTED by the SMF",
        "NRF records whatever the SMF declares at registration",
        "No operator verification at registration time",
        "Attacker controls their own registration profile",
        "→  Profile data = attacker-controlled data"],
       x=0.32, y=4.22, w=12.68, h=3.0,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S11 — Demo: Oracle Blocking (screenshot)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 13.33, 0.7, fill=RGBColor(0x0A,0x3D,0x1A))
rect(s, 0, 0.7, 13.33, 0.05, fill=GREEN)
txt(s, "Demo — Oracle Defense BLOCKING the Basic Attack",
    0.32, 0.06, 12, 0.55, size=22, bold=True, color=WHITE)

bar, _ = ss_bar(s, "AMF log: [Oracle-AMF] OCI REJECTED — S-NSSAI NOT in NRF profile → attack BLOCKED",
               0.32, 0.85, 12.68, fill=GREEN)
ss = img(s, SS+"Oracle_defense.png", x=0.32, y=1.15, w=12.68, h=5.5)
t1 = txt(s, "✓  Oracle defense blocks OCI when SMF-B's profile doesn't include SD=000001",
    0.45, 6.72, 12, 0.35, size=13, bold=True, color=GREEN)
animate(s, [ss, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S12 — Oracle Bypass: How It Works
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Oracle Bypass — NRF Profile Poisoning",
    "SMF-B registers with victim S-NSSAI in its own profile → Oracle check passes")

cb1 = card(s, "Bypass Steps",
       ["SMF-B adds SD=000001 to its own smfInfo at registration",
        "NRF records it — no operator verification performed",
        "Oracle check: SD=000001 IS in profile → OCI passes",
        "Attack succeeds even with Oracle defense enabled ✗"],
       x=0.32, y=1.22, w=6.1, h=2.65,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY)

cb2 = codebox(s,
    '# smf_b.yaml — SMF-B poisons its own profile\n'
    'info:\n'
    '  s_nssai:\n'
    '    - sst: 1\n'
    '      sd: 000001   # ← VICTIM slice (SMF-B does not serve this)\n'
    '    - sst: 1\n'
    '      sd: 000002   # ← SMF-B\'s actual slice\n\n'
    '# NRF just records this. No verification.',
    x=6.62, y=1.22, w=6.38, h=2.65,
    title="smf_b.yaml — registration with poisoned profile")

cb3 = card(s, "Why This Beats the Oracle",
       ["Oracle reads NRF profile (Field F: registeredNssais)",
        "Profile includes SD=000001 → slice_owned = true",
        "OCI accepted → throttle stored → attack works",
        "Root cause: trusting self-reported profile is insufficient"],
       x=0.32, y=4.07, w=12.68, h=2.65,
       bg_c=YELLOW, title_c=NAVY, item_c=GRAY)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S13 — Demo: NRF Profile Poisoning (screenshot)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 13.33, 0.7, fill=RGBColor(0x5C,0x0A,0x0A))
rect(s, 0, 0.7, 13.33, 0.05, fill=RED)
txt(s, "Demo — Oracle BYPASSED via NRF Profile Poisoning",
    0.32, 0.06, 12, 0.55, size=22, bold=True, color=WHITE)

b1, _ = ss_bar(s, "NRF/AMF log: Oracle check PASSES because SD=000001 is in SMF-B's poisoned profile",
               0.32, 0.85, 12.68, fill=RED)
ss1 = img(s, SS+"nrf poisoning.png", x=0.32, y=1.15, w=12.68, h=3.05)

b2, _ = ss_bar(s, "UERANSIM log: UE rejected — attack still works with Oracle enabled (bypass confirmed)",
               0.32, 4.28, 12.68, fill=ORANGE)
ss2 = img(s, SS+"oracle_defense2.png", x=0.32, y=4.58, w=12.68, h=2.25)

t1 = txt(s, "✗  Oracle bypass confirmed: profile poisoning defeats NRF profile check",
    0.45, 6.9, 12, 0.32, size=13, bold=True, color=RED)
animate(s, [ss1, ss2, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S14 — Root Cause + Our Approach
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Root Cause & Why We Need a Cryptographic Defense",
    "Self-reported profile data cannot be used as authorization evidence")

# 4-stage chain
for i,(col,num,t1,t2) in enumerate([
    (NAVY,  "Stage 1\n(No defense)",    "Attack succeeds","OCI stored blindly"),
    (ORANGE,"Stage 2\n(Oracle)",        "Blocks basic","Oracle passes → FAIL"),
    (RED,   "Stage 2 Bypass\n(Poison)","Profile poisoned","Attack back on"),
    (GREEN, "Stage 4\n(ECDSA Token)",   "nssf_policy","Profile irrelevant"),
]):
    bx = 0.32 + i*3.27
    rect(s, bx, 1.22, 3.1, 0.46, fill=col)
    txt(s, num, bx, 1.22, 3.1, 0.46, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    rect(s, bx, 1.68, 3.1, 1.4,
         fill=LGRAY if col!=RED else RGBColor(0xFF,0xEB,0xEE),
         line=col, lw=Pt(1.5))
    txt(s, t1, bx+0.1, 1.72, 2.9, 0.4, size=13, bold=True, color=NAVY if col!=RED else RED)
    txt(s, t2, bx+0.1, 2.12, 2.9, 0.4, size=12, color=GRAY)
    if i < 3:
        txt(s, "→", 3.3+i*3.27, 2.1, 0.28, 0.38, size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

cb1 = card(s, "Root Cause",
       ["NRF profile data is declared by the SMF itself",
        "NRF records what SMF claims at registration",
        "Attacker controls their own registration",
        "→ Any check using profile = bypassable"],
       x=0.32, y=3.32, w=6.1, h=2.45,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY)

cb2 = card(s, "Our Solution",
       ["Move authorization to NRF under OPERATOR policy",
        "Operator writes nssf_policy (not SMF's profile)",
        "NRF signs OCI authorization with ECDSA private key",
        "AMF verifies signature — cannot be forged without key"],
       x=6.62, y=3.32, w=6.38, h=2.45,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY)
animate(s, [cb1, cb2])

# ══════════════════════════════════════════════════════════════════════════════
# S15 — Defense: nssf_policy
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Defense: Operator-Controlled nssf_policy",
    "Written by network operator  |  SMF cannot modify it  |  Source IP-based")

cb1 = codebox(s,
    '# nrf.yaml — written by the OPERATOR\n'
    '# No SMF can change this by modifying its own registration\n\n'
    'nssf_policy:\n'
    '  - smf_addr: 127.0.0.4     # SMF-A\'s IP address\n'
    '    sst: 1\n'
    '    sd: 000001               # authorized for Slice A only\n'
    '    dnn: internet\n\n'
    '  - smf_addr: 127.0.0.24    # SMF-B\'s IP address\n'
    '    sst: 1\n'
    '    sd: 000002               # authorized for Slice B only\n'
    '    dnn: internet\n\n'
    '# SMF-B at 127.0.0.24 is NOT in policy for sd=000001\n'
    '# Even if its NRF profile claims 000001 → token DENIED',
    x=0.32, y=1.22, w=7.5, h=5.55, title="nrf.yaml — nssf_policy")

cb2 = card(s, "Why This Beats Profile Poisoning",
       ["Policy keyed by SMF SOURCE IP address",
        "SMF-B at 127.0.0.24 → allowed for 000002 only",
        "Profile claims 000001 → ignored",
        "NRF checks IP vs policy, not profile data",
        "Only token issued → DENIED logged"],
       x=8.05, y=1.22, w=4.95, h=3.0,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY)

cb3 = card(s, "What Happens to SMF-B",
       ["SMF-B requests token for SD=000001",
        "NRF: 127.0.0.24 not in policy for 000001",
        'NRF logs: "DENIED: NOT in operator policy"',
        "No token → AMF NULL-checks → reject in 313ns"],
       x=8.05, y=4.42, w=4.95, h=2.35,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY, sz=12.5)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S16 — Defense: Token Format
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Defense: ECDSA Scope-Token Format",
    "NRF private key signs the payload  |  secp256r1 (NIST P-256)  |  micro-ecc")

cb1 = codebox(s,
    'Token T  =  nf_id | sst | sd | dnn | expiry | ECDSA_sig\n\n'
    'where:\n'
    '  payload    = "nf_id|sst|sd|dnn|expiry"\n'
    '  hash       = SHA-256(payload)        // 32 bytes\n'
    '  ECDSA_sig  = secp256r1_sign(NRF_private_key, hash)\n'
    '             = 64 bytes  →  128 hex chars\n\n'
    'Example:\n'
    '  <UUID>|1|000001|internet|1749000000|ab3f...e7c2\n\n'
    'Full token length ≈ 194 characters\n'
    'SMF appends to OCI header:\n'
    '  3gpp-Sbi-Oci: ...; Scope-Token: <T>',
    x=0.32, y=1.22, w=7.8, h=5.55, title="Token structure — nrf_generate_scope_token()")

cb2 = card(s, "What Each Field Binds",
       ["nf_id: which NF was authorized",
        "sst + sd: which slice it covers",
        "dnn: which data network",
        "expiry: when this authorization expires",
        "ECDSA_sig: NRF's cryptographic proof"],
       x=8.35, y=1.22, w=4.65, h=3.3,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY)

cb3 = card(s, "Security Properties",
       ["Cannot be forged without NRF private key",
        "Bound to specific NF (replay prevention)",
        "Bound to specific slice (escalation prevention)",
        "Expires (stale token prevention)"],
       x=8.35, y=4.72, w=4.65, h=2.05,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY, sz=12.5)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S17 — Defense: AMF Verification
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Defense: AMF Verification — 9 Steps",
    "amf_verify_scope_token()  in  src/amf/sbi-path.c")

steps = [
    (RED,    "1","No Scope-Token present",           "NULL check → reject immediately (~313 ns)"),
    (BLUE,   "2","Parse token fields",               "split on '|': nf_id, sst, sd, dnn, expiry, sighex"),
    (ORANGE, "3","Check expiry",                     "time(NULL) > expiry → reject (before ECDSA)"),
    (BLUE,   "4","Decode hex signature",             "128 hex chars → 64 raw bytes"),
    (BLUE,   "5","Rebuild payload + SHA-256",        "hash = SHA-256(nf_id|sst|sd|dnn|expiry)"),
    (RED,    "6","ecdsa_verify(pubkey, hash, sig)",  "returns 0 if forged → reject (~1.6 ms)"),
    (ORANGE, "7","NF identity binding check",        "token nf_id ≠ OCI NF-Instance → reject"),
    (ORANGE, "8","Scope binding check",              "token sst:sd ≠ OCI S-NSSAI → reject"),
    (GREEN,  "9","All checks pass",                  "store throttle state ✓  legitimate overload"),
]
for i,(col,num,lbl,desc) in enumerate(steps):
    ry = 1.22 + i*0.66
    rect(s, 0.32, ry, 0.55, 0.52, fill=col)
    txt(s, num, 0.32, ry+0.09, 0.55, 0.32, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    rc = rect(s, 0.92, ry, 12.08, 0.52, fill=LGRAY, line=RGBColor(0xCC,0xCC,0xCC), lw=Pt(0.4))
    txt(s, f"{lbl}  —  {desc}", 1.08, ry+0.1, 11.8, 0.35, size=12.5, color=GRAY)
animate(s, [])  # steps are always visible for reference

# ══════════════════════════════════════════════════════════════════════════════
# S18 — Implementation: NRF
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Implementation: NRF Changes",
    "src/nrf/nnrf-handler.c  |  src/nrf/context.c  |  nrf.yaml")

cb1 = codebox(s,
    'static char *nrf_generate_scope_token(\n'
    '        const char *nf_id, uint8_t sst,\n'
    '        uint32_t sd, const char *dnn)\n'
    '{\n'
    '    /* 1. Build payload string */\n'
    '    snprintf(payload, sizeof(payload),\n'
    '             "%s|%u|%06x|%s|%ld",\n'
    '             nf_id, sst, sd, dnn, expiry);\n\n'
    '    /* 2. SHA-256 hash the payload */\n'
    '    ogs_sha256((const uint8_t *)payload,\n'
    '               strlen(payload), hash);\n\n'
    '    /* 3. ECDSA sign with NRF private key */\n'
    '    ecdsa_sign(g_nrf_privkey, hash, sig);\n\n'
    '    /* 4. Encode: 64 bytes → 128 hex chars */\n'
    '    snprintf(token, sizeof(token),\n'
    '             "%s|%s", payload, sig_hex);\n'
    '    return ogs_strdup(token);\n'
    '}',
    x=0.32, y=1.22, w=6.9, h=5.55,
    title="nrf_generate_scope_token() — src/nrf/nnrf-handler.c")

cb2 = card(s, "nssf_policy Parser",
       ["Reads smf_addr, sst, sd, dnn from nrf.yaml",
        "Stored in nrf_self()->nssf_policy[]",
        "On each SMF registration request:",
        "  → check source IP vs policy table",
        "  → if match: call nrf_generate_scope_token()",
        "  → return token in Nrf-Scope-Token header"],
       x=7.45, y=1.22, w=5.55, h=3.3,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=12.5)

cb3 = card(s, "Key File",
       ['src/nrf/nnrf-handler.c — nrf_generate_scope_token()',
        'src/nrf/context.c — nssf_policy YAML parser',
        'install/etc/open5gs/nrf.yaml — nssf_policy config'],
       x=7.45, y=4.72, w=5.55, h=2.05,
       bg_c=DARK_BG, title_c=ACCENT, item_c=WHITE, sz=11, tsz=12)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S19 — Implementation: SMF + AMF
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Implementation: SMF-A, SMF-B and AMF Changes",
    "src/smf/sbi-path.c  |  src/amf/sbi-path.c  |  compile-time flags")

cb1 = card(s, "SMF-A (Legitimate)",
       ['Reads Nrf-Scope-Token from NRF registration response',
        'Stores in smf_self()->oci_scope_token',
        'Appends to OCI: "...; Scope-Token: <T>"'],
       x=0.32, y=1.22, w=4.15, h=2.3,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY, sz=12.5)

cb2 = card(s, "SMF-B (Rogue)",
       ['Sends all-zero 128-hex fake signature',
        'Future expiry, valid-looking payload',
        'Exercises ECDSA reject path in AMF',
        'Compiled in at build time'],
       x=4.62, y=1.22, w=4.3, h=2.3,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY, sz=12.5)

cb3 = card(s, "Compile Flags (AMF)",
       ['ORACLE_DEFENSE_ENABLED — Stage 2 check',
        'TOKEN_DEFENSE_ENABLED  — Stage 4 ECDSA',
        'Both can be toggled independently'],
       x=9.12, y=1.22, w=3.88, h=2.3,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=12.5)

cb4 = codebox(s,
    '/* AMF latency measurement */\n'
    'clock_gettime(CLOCK_MONOTONIC, &tv0);\n'
    'vr = amf_verify_scope_token(\n'
    '         token, nf_id,\n'
    '         oci_sst, oci_sd,\n'
    '         oci_dnn, &reason);\n'
    'clock_gettime(CLOCK_MONOTONIC, &tv1);\n'
    'ns = (tv1.tv_sec-tv0.tv_sec)*1e9\n'
    '   + (tv1.tv_nsec-tv0.tv_nsec);\n'
    'ogs_warn("[Token-AMF] latency: %ld ns", ns);',
    x=0.32, y=3.72, w=6.9, h=3.05,
    title="AMF — clock_gettime() latency logging (src/amf/sbi-path.c)")

cb5 = card(s, "Public Key Caching",
       ['33-byte compressed secp256r1 point',
        'Loaded once from nrf_scope_public.key',
        'Cached in g_amf_pubkey[33] static global',
        'All subsequent calls: ECDSA math only',
        'Cold vs warm: only ~90µs difference'],
       x=7.45, y=3.72, w=5.55, h=3.05,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=12.5)
animate(s, [cb1, cb2, cb3, cb4, cb5])

# ══════════════════════════════════════════════════════════════════════════════
# S20 — Demo: NRF Token Issuance (screenshots)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 13.33, 0.7, fill=RGBColor(0x0A,0x3D,0x1A))
rect(s, 0, 0.7, 13.33, 0.05, fill=GREEN)
txt(s, "Demo — NRF Issues Scope-Token to SMF-A",
    0.32, 0.06, 12, 0.55, size=22, bold=True, color=WHITE)

b1, _ = ss_bar(s, "NRF log: AUTHORISED — SMF-A at 127.0.0.4 → issuing scope token for SD=000001",
               0.32, 0.85, 12.68, fill=GREEN)
ss1 = img(s, SS+"solution.png", x=0.32, y=1.15, w=12.68, h=2.55)

b2, _ = ss_bar(s, "NRF log: Nrf-Scope-Token attached to registration response",
               0.32, 3.82, 12.68, fill=BLUE)
ss2 = img(s, SS+"token_ask.png", x=0.32, y=4.12, w=12.68, h=2.65)

t1 = txt(s, "✓  NRF signs and returns Scope-Token  |  SMF-A stores it and includes in OCI header",
    0.45, 6.87, 12, 0.35, size=13, bold=True, color=GREEN)
animate(s, [ss1, ss2, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S21 — Demo: PDU Session Failing vs Success
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 13.33, 0.7, fill=NAVY)
rect(s, 0, 0.7, 13.33, 0.05, fill=ACCENT)
txt(s, "Demo — ECDSA Defense: PDU Failing (Attack) vs PDU Success (Defense)",
    0.32, 0.06, 12.5, 0.55, size=20, bold=True, color=WHITE)

b1, _ = ss_bar(s, "UERANSIM: PDU session FAILING — forged OCI token rejected, no throttle stored (attack blocked)",
               0.32, 0.85, 12.68, fill=RED)
ss1 = img(s, SS+"stage4.1.png", x=0.32, y=1.15, w=12.68, h=2.55)

b2, _ = ss_bar(s, "UERANSIM: PDU session SUCCESS — valid token accepted, UE connected on Slice A",
               0.32, 3.82, 12.68, fill=GREEN)
ss2 = img(s, SS+"stage4.2.png", x=0.32, y=4.12, w=12.68, h=2.65)

t1 = txt(s, "✓  ECDSA defense: forged OCI blocked  |  legitimate OCI accepted  |  UE PDU session up",
    0.45, 6.87, 12.5, 0.35, size=13, bold=True, color=GREEN)
animate(s, [ss1, ss2, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S22 — Expiry Bug
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Independent Finding: Open5GS OCI Expiry Bug",
    "Found during experiments  |  Affects all Open5GS operators using standard OCI")

cb1 = card(s, "✗  The Bug (Baseline Open5GS)",
       ["amf_overload_info_t had NO valid_until field",
        "Throttle stored in hash — never evicted",
        "After Period-of-Validity expires: UEs STILL rejected",
        "Throttle accumulates indefinitely over time",
        "Silent failure — nothing logs it as a bug"],
       x=0.32, y=1.22, w=5.8, h=3.0,
       bg_c=RGBColor(0xFF,0xEB,0xEE), title_c=RED, item_c=GRAY)

cb2 = card(s, "→  How We Found It",
       ["Running latency experiments (15s PoV)",
        "After 1st OCI: UEs kept being rejected",
        "Even after 15s window should have expired",
        "No new OCI events → no new samples",
        "Traced to: no eviction code in Open5GS"],
       x=6.32, y=1.22, w=6.68, h=3.0,
       bg_c=YELLOW, title_c=ORANGE, item_c=GRAY)

cb3 = codebox(s,
    '/* lib/sbi/message.h — struct added by us */\n'
    'typedef struct amf_overload_info_s {\n'
    '    int    reduction_metric;\n'
    '    time_t valid_until;      /* ← NEW FIELD */\n'
    '} amf_overload_info_t;\n\n'
    '/* src/amf/sbi-path.c — expiry eviction */\n'
    'if (oci_info->valid_until > 0 &&\n'
    '    time(NULL) > oci_info->valid_until) {\n'
    '    ogs_hash_set(overload_peers, key,\n'
    '        OGS_HASH_KEY_STRING, NULL);\n'
    '    ogs_free(oci_info);\n'
    '    oci_info = NULL;  /* cleared */\n'
    '}',
    x=0.32, y=4.42, w=7.5, h=3.35,
    title="Our fix — lib/sbi/message.h  +  src/amf/sbi-path.c")

cb4 = card(s, "✓  Our Fix",
       ["Added valid_until to struct (lib/sbi/message.h)",
        "Set at OCI storage time (time + PoV)",
        "Eviction check before PDU forwarding",
        "Throttle cleared when window expires",
        "Independent of attack — fixes baseline too"],
       x=8.05, y=4.42, w=4.95, h=3.35,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY, sz=12.5)
animate(s, [cb1, cb2, cb3, cb4])

# ══════════════════════════════════════════════════════════════════════════════
# S23 — Evaluation Setup
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Evaluation — Experimental Setup",
    "Single-host testbed  |  3 measurement paths  |  AMF log extraction")

cb1 = card(s, "Platform",
       ["Open5GS v2.7.6 on Ubuntu 22.04",
        "Intel Core i7, single host",
        "All NFs as separate processes",
        "UERANSIM for gNB + UE simulation",
        "micro-ecc: secp256r1, <2KB code"],
       x=0.32, y=1.22, w=4.25, h=3.5,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY)

cb2 = card(s, "3 Measurement Paths",
       ["No-Token (n=108): No defense; NULL-check only",
        "  → baseline, attack succeeds",
        "Valid-Token (n=47): SMF-A sends NRF-signed token",
        "  → defense accepts, OCI stored",
        "Forged-Token (n=131): SMF-B sends all-zero sig",
        "  → defense rejects, no throttle stored"],
       x=4.72, y=1.22, w=5.3, h=3.5,
       bg_c=RGBColor(0xFF,0xF3,0xE0), title_c=ORANGE, item_c=GRAY, sz=12.5)

cb3 = card(s, "How Samples Were Collected",
       ["Period-of-Validity = 15s (fast experiment cycle)",
        "AMF logs: grep [Token-AMF] prefix",
        "Latency extracted from log: verify latency: N ns",
        "Bytes: measured from captured HTTP messages",
        "All runs: fresh setup with expiry fix active"],
       x=10.22, y=1.22, w=2.8, h=3.5,
       bg_c=LGRAY, title_c=NAVY, item_c=GRAY, sz=11.5, tsz=12.5)

codebox(s,
    '# Extract latency samples from AMF log\n'
    'grep "Token-AMF.*latency" amf.log |\n'
    '  grep -o "[0-9]* ns"',
    x=0.32, y=4.92, w=5.0, h=1.88,
    title="Sample extraction command")

card(s, "Total: 286 Samples",
     ["108 no-token samples (baseline)",
      "47  valid-token samples (defense accepts)",
      "131 forged-token samples (defense rejects)"],
     x=5.52, y=4.92, w=7.5, h=1.88,
     bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=13)
animate(s, [cb1, cb2, cb3])

# ══════════════════════════════════════════════════════════════════════════════
# S24 — Evaluation: Latency Table + Fig1
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Evaluation — Verification Latency Results",
    "286 samples across 3 paths  |  ECDSA ~1.6ms  |  5000× over no-token baseline")

# Table
rows_d = [
    ["Path","n","Mean","Median","p95"],
    ["No Token (no defense)","108","313 ns","271 ns","534 ns"],
    ["Valid Token (ECDSA ✓)","47","1595 µs","1675 µs","1752 µs"],
    ["Forged Token (ECDSA ✗)","131","1618 µs","1653 µs","1762 µs"],
]
cw=[4.1,1.0,1.9,1.9,1.9]; cx=[0.32]; [cx.append(cx[-1]+cw[i]) for i in range(len(cw)-1)]
for ri,row in enumerate(rows_d):
    for ci,cell in enumerate(row):
        is_h = ri==0
        fc = NAVY if is_h else (LIGHT if ri%2 else WHITE)
        tc = WHITE if is_h else (NAVY if ci==0 else GRAY)
        rect(s, cx[ci], 1.22+ri*0.46, cw[ci], 0.46,
             fill=fc, line=RGBColor(0xBB,0xBB,0xBB), lw=Pt(0.4))
        txt(s, cell, cx[ci]+0.07, 1.26+ri*0.46, cw[ci]-0.12, 0.36,
            size=13, bold=(is_h or ci==0), color=tc,
            align=PP_ALIGN.CENTER if ci>0 else PP_ALIGN.LEFT)

fig = img(s, IMG+"fig1_latency_bytes.png", x=0.32, y=3.1, w=12.68)

t1 = txt(s, "5000× overhead vs no-token BUT: 1.6ms / 15s = 0.011% of AMF time — negligible in practice",
    0.32, 7.15, 12.68, 0.28, size=12, bold=True, color=NAVY)
animate(s, [fig, t1])

# ══════════════════════════════════════════════════════════════════════════════
# S25 — Evaluation: CDF + Side Channel
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Evaluation — CDF & Timing Side-Channel Analysis",
    "No timing oracle: valid vs forged differ by <1.5%  |  +209B per OCI message")

fig = img(s, IMG+"fig2_cdf_timeline.png", x=0.32, y=1.22, w=8.6, h=4.0)

cb1 = card(s, "No Timing Side-Channel",
       ["Valid token mean:   1595 µs",
        "Forged token mean: 1618 µs",
        "Difference:           23 µs  (<1.5%)",
        "Within measurement noise",
        "ecdsa_verify() runs to completion",
        "regardless of result → no oracle"],
       x=9.15, y=1.22, w=3.88, h=4.0,
       bg_c=RGBColor(0xE8,0xF5,0xE9), title_c=GREEN, item_c=GRAY, sz=12.5)

cb2 = card(s, "Bytes Overhead",
       ["Without token: 201 B",
        "With token:    410 B  (+209B, 2.04×)",
        "Token = 194 chars (UUID + fields + 128-hex sig)",
        "Field name = 15 chars ('; Scope-Token: ')",
        "Bandwidth: 209×8/15s = 111 bps per SMF",
        "→  Negligible in any 5G deployment"],
       x=0.32, y=5.42, w=12.68, h=1.85,
       bg_c=LIGHT, title_c=NAVY, item_c=GRAY, sz=13)
animate(s, [fig, cb1, cb2])

# ══════════════════════════════════════════════════════════════════════════════
# S26 — Security Summary
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Security Analysis — What the Defense Covers",
    "Demonstrated on testbed  +  code-level enforcement properties")

items = [
    (RED,    "✗→✓", "Basic OCI Poisoning",
     "DEMONSTRATED: forged OCI rejected in ~1.6ms. No throttle stored. 131 samples."),
    (RED,    "✗→✓", "NRF Profile Poisoning",
     'DEMONSTRATED: nssf_policy denies token to SMF-B. Logs: "DENIED: NOT in operator policy".'),
    (ORANGE, "✓",   "Token Expiry",
     "CODE: time(NULL) > expiry checked before ECDSA. Expired token rejected in ~313ns."),
    (ORANGE, "✓",   "NF Identity Binding",
     "CODE: token nf_id must match OCI NF-Instance field. Prevents replay from different NF."),
    (ORANGE, "✓",   "Scope Escalation",
     "CODE: token sst:sd must match OCI S-NSSAI. Valid SD=000002 token cannot cover SD=000001."),
    (BLUE,   "ℹ",   "Key Compromise",
     "DESIGN: NRF private key is the trust anchor. Standard key management practices apply."),
]
sbs = []
for i,(col,sym,title,body) in enumerate(items):
    ry = 1.22 + i*0.98
    rect(s, 0.32, ry, 0.5, 0.82, fill=col)
    txt(s, sym, 0.32, ry+0.18, 0.5, 0.44, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    b = rect(s, 0.88, ry, 12.12, 0.82, fill=LGRAY, line=RGBColor(0xCC,0xCC,0xCC), lw=Pt(0.4))
    txt(s, title, 1.05, ry+0.07, 5, 0.3, size=14, bold=True, color=NAVY)
    txt(s, body, 1.05, ry+0.42, 11.8, 0.34, size=12.5, color=GRAY)
    sbs.append(b)
animate(s, sbs)

# ══════════════════════════════════════════════════════════════════════════════
# S27 — Contributions Summary
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Summary of Contributions")

contribs = [
    (RED,   "Attack",    "OCI Poisoning — Demonstrated on Live Testbed",
     "One forged HTTP header. 100% PDU rejection for victim slice. No flooding, no anomalous traffic. Stealthy."),
    (ORANGE,"Bypass",   "Oracle Defense Bypass — Demonstrated",
     "Implemented WO 2023/038756 A1 Oracle. Showed it is bypassable via NRF profile poisoning. Self-reported data is insufficient."),
    (BLUE,  "Defense",  "ECDSA Scope-Token — Implemented + Measured",
     "Operator-controlled nssf_policy. secp256r1 ECDSA signing by NRF. 9-step AMF verification. ~1.6ms, no side-channel."),
    (GREEN, "Bug Fix",  "Open5GS Expiry Bug — Found + Fixed",
     "Added valid_until field + eviction code. Missing from baseline Open5GS. Affects all OCI users independently of attack."),
    (NAVY,  "Eval",     "Empirical Measurement — 286 Samples",
     "3 paths. Latency table + CDFs. <1.5% timing difference. +209B bytes overhead (111 bps — negligible)."),
]
for i,(col,cat,title,body) in enumerate(contribs):
    ry = 1.22 + i*1.18
    rect(s, 0.32, ry, 0.18, 1.05, fill=col)
    b = rect(s, 0.52, ry, 12.48, 1.05, fill=LGRAY, line=RGBColor(0xCC,0xCC,0xCC), lw=Pt(0.4))
    rect(s, 0.65, ry+0.1, 1.25, 0.28, fill=col)
    txt(s, cat, 0.65, ry+0.1, 1.25, 0.28, size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    txt(s, title, 2.05, ry+0.1, 10, 0.3, size=14, bold=True, color=NAVY)
    txt(s, body, 0.68, ry+0.52, 12.1, 0.45, size=12.5, color=GRAY)
animate(s, [])

# ══════════════════════════════════════════════════════════════════════════════
# S28 — Conclusions
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "Conclusions")

c1 = card(s, "What We Showed",
      ["3GPP TS 29.500 OCI has no auth — any registered NF can block any slice",
       "OCI Poisoning attack: one HTTP header, 100% slice disruption",
       "Oracle defense (WO 2023/038756 A1) bypassable via profile poisoning",
       "ECDSA Scope-Token defense: operator policy, cryptographic proof",
       "~1.6ms overhead per 15s window, no side-channel, +209B/message",
       "Fixed Open5GS expiry bug independently"],
      x=0.32, y=1.22, w=6.4, h=5.9,
      bg_c=LIGHT, title_c=NAVY, item_c=GRAY)

c2 = card(s, "Future Work",
      ["Roaming: HPLMN + VPLMN NRF token coordination",
       "Higher NF density: 100+ concurrent SMFs",
       "3GPP standardization: Scope-Token in TS 29.500",
       "SCP enforcement: extend to Service Comm. Proxy",
       "Key rotation: reissue tokens after NRF key update"],
      x=7.0, y=1.22, w=5.98, h=5.9,
      bg_c=RGBColor(0xFF,0xF3,0xE0), title_c=ORANGE, item_c=GRAY)
animate(s, [c1, c2])

# ══════════════════════════════════════════════════════════════════════════════
# S29 — Thank You
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, DARK_BG)
rect(s, 0, 0, 0.42, 7.5, fill=NAVY)
rect(s, 0.42, 0, 0.07, 7.5, fill=ACCENT)

t1 = txt(s, "Thank You", 0.78, 1.5, 12, 0.95, size=56, bold=True, color=WHITE)
t2 = txt(s, "Questions & Discussion", 0.78, 2.6, 12, 0.55, size=26, color=ACCENT, font="Calibri Light")
rect(s, 0.78, 3.3, 10.5, 0.06, fill=ACCENT)
t3 = txt(s, "Akanksha Dadhich", 0.78, 3.48, 10, 0.38, size=18, bold=True, color=WHITE)
t4 = txt(s, "M.Tech Thesis II  |  ISRDC Lab  |  CSE, IIT Bombay",
    0.78, 3.88, 11, 0.32, size=13, color=RGBColor(0xAA,0xCC,0xFF))
t5 = txt(s, "Guide: Prof. Virendra Singh       Mentor: Prof. Sarath Babu",
    0.78, 4.2, 11, 0.32, size=12, color=RGBColor(0x88,0xAA,0xDD))
rect(s, 0.78, 4.72, 10.5, 0.04, fill=RGBColor(0x33,0x44,0x66))

recap = [
    "Attack  :  OCI Poisoning → 100% PDU rejection, one forged HTTP header",
    "Bypass  :  Oracle defense bypassable via NRF profile poisoning",
    "Defense :  ECDSA Scope-Token | ~1.6ms | no side-channel | +209B",
    "Fix     :  Open5GS OCI expiry bug — valid_until missing from baseline",
]
rt = []
for i,r in enumerate(recap):
    rt.append(txt(s, r, 0.78, 4.9+i*0.44, 12, 0.38, size=12.5,
        color=RGBColor(0x88,0xAA,0xCC), font="Consolas"))
animate(s, [t2, t3, t4, t5] + rt)

# ── Save ──────────────────────────────────────────────────────────────────────
out = "/home/akansha/open5gs/thesis_presentation.pptx"
prs.save(out)
print(f"Saved: {out}")
print(f"Total slides: {len(prs.slides)}")
