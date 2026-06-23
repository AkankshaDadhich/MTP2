#!/usr/bin/env python3
"""
Single ECC foundations slide — point addition, doubling, ECDLP.
Matches make_ppt.py style exactly.
Output: ecc_slide.pptx  (insert after S15 / before S16 in thesis_presentation.pptx)
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

NAVY    = RGBColor(0x0D, 0x2F, 0x6F)
BLUE    = RGBColor(0x15, 0x65, 0xC0)
ACCENT  = RGBColor(0x00, 0xB0, 0xFF)
RED     = RGBColor(0xC6, 0x28, 0x28)
GREEN   = RGBColor(0x1B, 0x5E, 0x20)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT   = RGBColor(0xE3, 0xF2, 0xFD)
DARK_BG = RGBColor(0x0A, 0x1A, 0x3A)
GRAY    = RGBColor(0x44, 0x44, 0x44)
LGRAY   = RGBColor(0xF4, 0xF4, 0xF4)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def bg(slide, color):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color

def rect(slide, x, y, w, h, fill=None, line=None, lw=Pt(0.75)):
    sh = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    else: sh.fill.background()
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

def hdr(slide, title, sub=None):
    rect(slide, 0, 0, 13.33, 1.05, fill=NAVY)
    rect(slide, 0, 1.05, 13.33, 0.06, fill=ACCENT)
    txt(slide, title, 0.32, 0.08, 11, 0.6, size=26, bold=True, color=WHITE)
    if sub:
        txt(slide, sub, 0.32, 0.65, 12.5, 0.35, size=12, color=ACCENT, italic=True)

def codebox(slide, code, x, y, w, h, title=None, sz=11):
    rect(slide, x, y, w, h, fill=DARK_BG, line=ACCENT, lw=Pt(1))
    cy = y
    if title:
        rect(slide, x, y, w, 0.3, fill=NAVY)
        txt(slide, title, x+0.12, y+0.03, w-0.2, 0.27,
            size=10, bold=True, color=ACCENT, font="Consolas")
        cy += 0.32; h -= 0.32
    txt(slide, code, x+0.14, cy+0.05, w-0.28, h-0.1, size=sz, color=WHITE, font="Consolas")

def card(slide, title, items, x, y, w, h,
         bg_c=LGRAY, title_c=NAVY, item_c=GRAY, sz=12.5, tsz=14, marker="▸"):
    rect(slide, x, y, w, h, fill=bg_c, line=RGBColor(0xCC, 0xCC, 0xCC), lw=Pt(0.5))
    cy = y + 0.14
    if title:
        txt(slide, title, x+0.15, cy, w-0.3, 0.36, size=tsz, bold=True, color=title_c)
        cy += 0.39
    for it in items:
        txt(slide, f"{marker}  {it}", x+0.15, cy, w-0.3, 0.37, size=sz, color=item_c)
        cy += 0.39

# ══════════════════════════════════════════════════════════════════════════════
# Slide: ECC foundations
# Insert after S15 (nssf_policy) and before S16 (token format) in thesis pptx
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
hdr(s, "ECC Foundations — Point Addition, Doubling & the One-Way Trapdoor",
    "secp256r1 (P-256)  |  same curve as TLS 1.3  |  private key = 32 B  |  public key = 33 B")

# ── Left column: ASCII diagrams ───────────────────────────────────────────────
LX, LW = 0.32, 6.1

codebox(s,
    "P + Q   two DIFFERENT points\n"
    "\n"
    " y|\n"
    "  |   * P\n"
    "  |    \\\n"
    "  |     * Q       draw SECANT line through P and Q\n"
    "  |      \\\n"
    "  |       * R'    line hits curve at a 3rd point R'\n"
    "  |\n"
    "  |   reflect R' over x-axis\n"
    "  |\n"
    "  |       *  <--  P + Q",
    x=LX, y=1.22, w=LW, h=2.65,
    title="Rule 1: P + Q  (secant line)")

codebox(s,
    "P + P   SAME point — no unique line through 1 point!\n"
    "\n"
    " As Q slides closer and closer to P,\n"
    " the secant line ROTATES until it becomes the TANGENT\n"
    " (tangent = limit of secant as Q -> P)\n"
    "\n"
    " y|\n"
    "  |  * P  <-- tangent just TOUCHES here\n"
    "  |  /\n"
    "  | /      tangent still hits curve again at R'\n"
    "  |* R'\n"
    "  |\n"
    "  |  *  <--  reflect R' over x-axis  ->  2P",
    x=LX, y=4.00, w=LW, h=3.27,
    title="Rule 2: P + P  (tangent line — limit of secant as Q approaches P)")

# ── Right column ──────────────────────────────────────────────────────────────
RX, RW = 6.55, 6.45

# k x G card
card(s, "k × G  =  repeated point addition  (fast)",
     ["2G  =  tangent at G                    [Rule 2]",
      "3G  =  line through 2G and G           [Rule 1]",
      "4G  =  tangent at 2G                   [Rule 2]",
      "7G  =  4G + 2G + G  (double-and-add)   [1+2]",
      "Any 256-bit k  →  ~256 steps  →  very fast"],
     x=RX, y=1.22, w=RW, h=2.55,
     bg_c=LIGHT, title_c=NAVY, item_c=GRAY)

# ECDLP card
card(s, "Why you CANNOT find k from Q  (ECDLP)",
     ["All coords computed mod p  (p = 78-digit prime)",
      "mod p scatters points pseudo-randomly over a grid",
      "Step 500 and step 501 look completely unrelated",
      "No pattern  →  no shortcut to count how many hops",
      "Best known attack: 2¹²⁸ tries ≈ age of universe × 10²⁰"],
     x=RX, y=3.90, w=RW, h=2.55,
     bg_c=RGBColor(0xFF, 0xEB, 0xEE), title_c=RED, item_c=GRAY)

# In-code note
codebox(s,
    "k = g_nrf_privkey  (32 B, /dev/urandom)    <- STAYS IN NRF ONLY\n"
    "Q = g_nrf_pubkey   (33 B compressed point)  <- SHARED WITH AMF\n"
    "AMF calls ecdsa_verify(Q, hash, sig)  -- has Q, CANNOT find k  ->  CANNOT forge",
    x=RX, y=6.58, w=RW, h=0.70,
    title=None, sz=10)

out = "/home/akansha/open5gs/ecc_slide.pptx"
prs.save(out)
print(f"Saved:  {out}")
print("Insert this slide after S15 (nssf_policy) and before S16 (token format).")
