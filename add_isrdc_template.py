#!/usr/bin/env python3
"""
Add ISRDC Lab header + footer to existing MTP-2 PPT.
- Blue header bar behind title (title text → gold)
- Blue footer bar with "ISRDC, CSE, IIT BOMBAY" left, page number right
All animations, pictures, and content are untouched.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from lxml import etree
import copy

SRC  = "/home/akansha/Downloads/Copy of MTP_2_meet2.pptx"
OUT  = "/home/akansha/open5gs/MTP2_ISRDC_Template.pptx"

BLUE  = RGBColor(0x2E, 0x5A, 0x87)
GOLD  = RGBColor(0xFF, 0xBF, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT  = "Calibri"

prs = Presentation(SRC)
SW  = prs.slide_width
SH  = prs.slide_height

# ── helpers ───────────────────────────────────────────────────────────────────

def _add_rect_behind(slide, left, top, w, h, color):
    """Add solid-colour rectangle and send it behind all other shapes."""
    shape = slide.shapes.add_shape(1, left, top, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    sp = shape._element
    spTree = sp.getparent()
    spTree.remove(sp)
    # insert after the two mandatory group-level nodes (nvGrpSpPr, grpSpPr)
    spTree.insert(2, sp)
    return shape

def _add_rect(slide, left, top, w, h, color):
    shape = slide.shapes.add_shape(1, left, top, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def _add_text(slide, text, left, top, w, h,
              size=11, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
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

# ── per-slide processing ──────────────────────────────────────────────────────

slides = list(prs.slides)

for slide_num, slide in enumerate(slides, 1):
    is_title_slide = (slide_num == 1)

    # ── 1. Header bar ─────────────────────────────────────────────────────────
    if is_title_slide:
        hdr_h = Inches(2.10)   # covers full title + subtitle block
    else:
        hdr_h = Inches(0.80)   # covers title placeholder (h ≈ 0.63")

    _add_rect_behind(slide, 0, 0, SW, hdr_h, BLUE)

    # ── 2. Make all title-area text gold so it shows on blue background ───────
    for sh in slide.shapes:
        if sh.shape_type != 14 or not sh.has_text_frame:
            continue
        top_in = sh.top / 914400
        # title placeholders sit at top ≈ 0.10"  (title slide ≈ 0.15")
        if (is_title_slide and top_in < 2.0) or (not is_title_slide and top_in < 0.80):
            for para in sh.text_frame.paragraphs:
                for run in para.runs:
                    if run.text.strip():
                        run.font.color.rgb = GOLD
                        run.font.bold      = True

    # ── 3. Footer bar (added in front — sits over the very bottom edge) ───────
    ftr_h   = Emu(int(0.33 * 914400))
    ftr_top = SH - ftr_h
    _add_rect(slide, 0, ftr_top, SW, ftr_h, BLUE)

    # "ISRDC, CSE, IIT BOMBAY"
    _add_text(slide,
              "ISRDC, CSE,  IIT BOMBAY",
              Inches(0.15), ftr_top + Emu(int(0.03 * 914400)),
              Inches(5), ftr_h,
              size=11, bold=True, color=WHITE)

    # page number
    _add_text(slide,
              str(slide_num),
              SW - Inches(0.55), ftr_top + Emu(int(0.03 * 914400)),
              Inches(0.45), ftr_h,
              size=11, color=WHITE, align=PP_ALIGN.RIGHT)

# ── save ──────────────────────────────────────────────────────────────────────
prs.save(OUT)
print(f"Saved → {OUT}  ({len(slides)} slides)")
