#!/usr/bin/env python3
"""
Add ISRDC Lab header + footer to thesis_presentation (Copy 2).pptx
and insert screenshots into slides that lack images.

The PPT has a dark background, so:
  - Header: thin blue bar at top (ISRDC brand colour, slightly transparent)
  - Footer: blue bar at bottom with "ISRDC, CSE, IIT BOMBAY" + page number
  - Title text left untouched (it's already nicely styled in cyan/white)
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import copy, os

SRC = "/home/akansha/open5gs/thesis_presentation (Copy 2).pptx"
OUT = "/home/akansha/open5gs/thesis_presentation_ISRDC_Final.pptx"

BLUE  = RGBColor(0x1A, 0x47, 0x7B)   # deep brand blue
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT  = "Calibri"

SS = "/home/akansha/open5gs/ss"
FIG = "/home/akansha/open5gs"

prs = Presentation(SRC)
SW  = prs.slide_width
SH  = prs.slide_height

# ── helpers ───────────────────────────────────────────────────────────────────

def _add_rect_front(slide, left, top, w, h, color, alpha_pct=None):
    """Add solid rectangle at the FRONT (default) of the z-order."""
    shape = slide.shapes.add_shape(1, left, top, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    if alpha_pct is not None:
        # apply transparency via lumMod on the fill colour element
        sp = shape._element
        solidFill = sp.find('.//' + qn('a:solidFill'))
        if solidFill is not None:
            srgb = solidFill.find(qn('a:srgbClr'))
            if srgb is not None:
                alpha_elem = etree.SubElement(srgb, qn('a:alpha'))
                alpha_elem.set('val', str(int((100 - alpha_pct) * 1000)))
    return shape

def _add_rect_behind(slide, left, top, w, h, color):
    """Add solid rectangle BEHIND all existing shapes."""
    shape = slide.shapes.add_shape(1, left, top, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    sp = shape._element
    spTree = sp.getparent()
    spTree.remove(sp)
    spTree.insert(2, sp)
    return shape

def _add_text(slide, text, left, top, w, h,
              size=10, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    txb = slide.shapes.add_textbox(left, top, w, h)
    tf  = txb.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size      = Pt(size)
    r.font.bold      = bold
    r.font.name      = FONT
    r.font.color.rgb = color
    return txb

def _add_image_fit(slide, img_path, left, top, max_w, max_h):
    """Add image scaled to fit within max_w × max_h while keeping aspect ratio."""
    from PIL import Image as PILImage
    try:
        with PILImage.open(img_path) as im:
            iw, ih = im.size
    except Exception:
        iw, ih = 1920, 1080
    scale = min(max_w / iw, max_h / ih)
    w = int(iw * scale)
    h = int(ih * scale)
    # centre within the bounding box
    cx = left + (max_w - w) // 2
    cy = top  + (max_h - h) // 2
    return slide.shapes.add_picture(img_path, cx, cy, w, h)

# ── constants ─────────────────────────────────────────────────────────────────
HDR_H   = Emu(int(0.28 * 914400))   # thin 0.28" header bar at top
FTR_H   = Emu(int(0.30 * 914400))   # 0.30" footer bar at bottom
FTR_TOP = SH - FTR_H

slides = list(prs.slides)

for slide_num, slide in enumerate(slides, 1):

    # ── 1. Header bar (behind everything) ────────────────────────────────────
    _add_rect_behind(slide, 0, 0, SW, HDR_H, BLUE)

    # "ISRDC  |  IIT BOMBAY" in header (small, right-aligned)
    _add_text(slide,
              "ISRDC  |  CSE, IIT BOMBAY",
              SW - Inches(2.6), Emu(int(0.03 * 914400)),
              Inches(2.5), HDR_H,
              size=9, bold=False, color=WHITE, align=PP_ALIGN.RIGHT)

    # ── 2. Footer bar (in front so it covers the bottom edge) ─────────────────
    _add_rect_front(slide, 0, FTR_TOP, SW, FTR_H, BLUE)

    # "ISRDC, CSE, IIT BOMBAY" — left
    _add_text(slide,
              "ISRDC, CSE,  IIT BOMBAY",
              Inches(0.15), FTR_TOP + Emu(int(0.03 * 914400)),
              Inches(5), FTR_H,
              size=10, bold=True, color=WHITE)

    # Page number — right
    _add_text(slide,
              str(slide_num),
              SW - Inches(0.55), FTR_TOP + Emu(int(0.03 * 914400)),
              Inches(0.45), FTR_H,
              size=10, color=WHITE, align=PP_ALIGN.RIGHT)


# ── 3. Add screenshots to slides without images ───────────────────────────────
# Available area per slide (below header, above footer)
# Header ends at HDR_H, footer starts at FTR_TOP
# Content safe zone: top = HDR_H + title area (~1.0"), bottom = FTR_TOP - 0.1"

def content_zone(title_h_in=1.0):
    """Return (left, top, max_w, max_h) in Emu for image placement."""
    top  = HDR_H + Inches(title_h_in)
    bot  = FTR_TOP - Inches(0.05)
    left = Inches(0.15)
    w    = SW - Inches(0.30)
    h    = bot - top
    return left, top, w, h

# Slide 6 — Threat Model: show attack log (stage1_attack)
sl = slides[5]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    # push image to right half so left bullet text stays visible
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "stage1_attack.png"),
                   img_left, T, img_w, H)

# Slide 7 — Attack Steps: show rejection screenshot
sl = slides[6]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "stage1_rejected_Ss.png"),
                   img_left, T, img_w, H)

# Slide 10 — Oracle Defense: show oracle blocking screenshot
sl = slides[9]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "Oracle_defense.png"),
                   img_left, T, img_w, H)

# Slide 12 — NRF Profile Poisoning Bypass: show poisoning log
sl = slides[11]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "nrf poisoning.png"),
                   img_left, T, img_w, H)

# Slide 14 — Root Cause / Why Cryptographic Defense: solution overview
sl = slides[13]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "solution.png"),
                   img_left, T, img_w, H)

# Slide 18 — NRF Changes: token issuance log
sl = slides[17]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "token_ask.png"),
                   img_left, T, img_w, H)

# Slide 22 — Expiry Bug: show rejection screenshot as evidence
sl = slides[21]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(SS, "stage1_rejected_Ss.png"),
                   img_left, T, img_w, H)

# Slide 23 — Evaluation Setup: fig1 preview (latency overview)
sl = slides[22]
if sum(1 for s in sl.shapes if s.shape_type == 13) == 0:
    L, T, W, H = content_zone(1.5)
    img_left = L + W // 2
    img_w    = W // 2 - Inches(0.1)
    _add_image_fit(sl, os.path.join(FIG, "fig1_latency_bytes.png"),
                   img_left, T, img_w, H)

# ── save ──────────────────────────────────────────────────────────────────────
prs.save(OUT)
print(f"Saved → {OUT}  ({len(slides)} slides)")
