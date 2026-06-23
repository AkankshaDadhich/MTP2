#!/usr/bin/env python3
"""
ECC visual explainer slide — real curve diagrams embedded in PPTX.
Output: ecc_visual.pptx
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Curve: y² = x³ - x + 1 ────────────────────────────────────────────────
def f(x):    return x**3 - x + 1
def fp(x):   return 3*x**2 - 1   # f'(x) for tangent slope

def yp(x):
    v = f(x)
    return float(np.sqrt(v)) if v >= 0 else np.nan

x_all = np.linspace(-1.32, 2.4, 4000)
Y1 = np.array([yp(x) for x in x_all])
Y2 = -Y1

BGCOL  = '#0A1A3A'
CURVCL = '#00B0FF'

def base_ax():
    fig, ax = plt.subplots(figsize=(4.8, 4.4))
    fig.patch.set_facecolor(BGCOL)
    ax.set_facecolor(BGCOL)
    ax.plot(x_all, Y1, color=CURVCL, lw=2.5)
    ax.plot(x_all, Y2, color=CURVCL, lw=2.5)
    ax.axhline(0, color='#334466', lw=0.8)
    ax.axvline(0, color='#334466', lw=0.8)
    for sp in ['top','right']: ax.spines[sp].set_visible(False)
    for sp in ['bottom','left']: ax.spines[sp].set_color('#334466')
    ax.tick_params(colors='#556677', labelsize=7.5)
    ax.set_xlim(-1.45, 2.35)
    ax.set_ylim(-2.6, 2.9)
    return fig, ax

# ─────────────────────────────────────────────────────────────────────────────
# Figure 1 — P + Q  (secant line)
# ─────────────────────────────────────────────────────────────────────────────
Px, Py = -0.7, yp(-0.7)
Qx, Qy = 1.05, yp(1.05)
m_pq = (Qy - Py) / (Qx - Px)
b_pq = Py - m_pq * Px
Rx  = m_pq**2 - Px - Qx          # Vieta: sum of x-roots = m²
RyL = m_pq * Rx + b_pq           # R' y (on line = on curve)
RyR = -RyL                        # P+Q (reflection)

fig, ax = base_ax()
# secant line
xL = np.linspace(-1.3, 2.15, 200)
ax.plot(xL, m_pq*xL + b_pq, color='#FFA726', lw=2, ls='--', zorder=2)
# dashed vertical (reflection)
ax.plot([Rx, Rx], [RyL, RyR], color='#FFFFFF', lw=1.2, ls=':', zorder=3)
# points
ax.plot(Px,  Py,  'o', color='#69F0AE', ms=11, zorder=5)
ax.plot(Qx,  Qy,  'o', color='#40C4FF', ms=11, zorder=5)
ax.plot(Rx,  RyL, 's', color='#FF5252', ms=9,  zorder=5)
ax.plot(Rx,  RyR, '*', color='#FFD600', ms=15, zorder=5)
# labels
kw = dict(fontfamily='DejaVu Sans', fontweight='bold')
ax.annotate('P',    (Px, Py),   xytext=(-22,  6), textcoords='offset points', color='#69F0AE', fontsize=13, **kw)
ax.annotate('Q',    (Qx, Qy),   xytext=(  6,  5), textcoords='offset points', color='#40C4FF', fontsize=13, **kw)
ax.annotate("R'",   (Rx, RyL),  xytext=(  6,  5), textcoords='offset points', color='#FF5252', fontsize=12, **kw)
ax.annotate('P+Q ★',(Rx, RyR),  xytext=(  6,-16), textcoords='offset points', color='#FFD600', fontsize=13, **kw)
# annotation box
ax.text(-1.35, -2.35,
        'Line through P, Q\nhits curve at R\'\nReflect R\' → P+Q',
        color='#FFA726', fontsize=9, style='italic',
        bbox=dict(boxstyle='round,pad=0.35', fc='#0D2040', ec='#FFA726', alpha=0.9))
ax.set_title('P + Q  (two different points)', color='#00B0FF', fontsize=11, pad=7, fontweight='bold')
plt.tight_layout(pad=0.4)
plt.savefig('/tmp/ecc_pq.png', dpi=150, facecolor=BGCOL, bbox_inches='tight')
plt.close()

# ─────────────────────────────────────────────────────────────────────────────
# Figure 2 — P + P  (tangent line)
# ─────────────────────────────────────────────────────────────────────────────
Px2, Py2 = -0.7, yp(-0.7)
m_t  = fp(Px2) / (2 * Py2)       # implicit diff: dy/dx = (3x²-1)/(2y)
b_t  = Py2 - m_t * Px2
Rx2  = m_t**2 - 2 * Px2          # Vieta for double root
Ry2L = m_t * Rx2 + b_t
Ry2R = -Ry2L                      # 2P

fig, ax = base_ax()
# tangent line
xL2 = np.linspace(-1.35, 2.2, 200)
ax.plot(xL2, m_t*xL2 + b_t, color='#FFA726', lw=2, ls='--', zorder=2)
# approaching arrow (Q → P)
Qapx, Qapy = Px2+0.55, yp(Px2+0.55)
ax.annotate('', xy=(Px2+0.1, yp(Px2+0.1)), xytext=(Qapx, Qapy),
            arrowprops=dict(arrowstyle='->', color='#888888', lw=1.5))
ax.text(Qapx-0.05, Qapy+0.15, 'Q→P', color='#8899AA', fontsize=9, style='italic')
# dashed vertical
ax.plot([Rx2, Rx2], [Ry2L, Ry2R], color='#FFFFFF', lw=1.2, ls=':', zorder=3)
# points
ax.plot(Px2,  Py2,  'o', color='#69F0AE', ms=13, zorder=5)
ax.plot(Rx2,  Ry2L, 's', color='#FF5252', ms=9,  zorder=5)
ax.plot(Rx2,  Ry2R, '*', color='#FFD600', ms=15, zorder=5)
# labels
ax.annotate('P',    (Px2,  Py2),  xytext=(-22,  6), textcoords='offset points', color='#69F0AE', fontsize=13, **kw)
ax.annotate("R'",   (Rx2,  Ry2L), xytext=(  6,  5), textcoords='offset points', color='#FF5252', fontsize=12, **kw)
ax.annotate('2P ★', (Rx2,  Ry2R), xytext=(  6,-16), textcoords='offset points', color='#FFD600', fontsize=13, **kw)
ax.text(-1.35, -2.35,
        'Cannot draw line through\none point → use TANGENT\n(limit of secant as Q→P)',
        color='#FFA726', fontsize=9, style='italic',
        bbox=dict(boxstyle='round,pad=0.35', fc='#0D2040', ec='#FFA726', alpha=0.9))
ax.set_title('P + P  (tangent line  ← the tricky one!)', color='#00B0FF', fontsize=11, pad=7, fontweight='bold')
plt.tight_layout(pad=0.4)
plt.savefig('/tmp/ecc_pp.png', dpi=150, facecolor=BGCOL, bbox_inches='tight')
plt.close()

print("Matplotlib figures saved.")

# ─────────────────────────────────────────────────────────────────────────────
# PPTX Slide
# ─────────────────────────────────────────────────────────────────────────────
NAVY    = RGBColor(0x0D, 0x2F, 0x6F)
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

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def bg(sl, c):
    f = sl.background.fill; f.solid(); f.fore_color.rgb = c

def rect(sl, x, y, w, h, fill=None, line=None, lw=Pt(0.75)):
    sh = sl.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    else:    sh.fill.background()
    sh.line.fill.background()
    if line: sh.line.color.rgb = line; sh.line.width = lw
    return sh

def txt(sl, text, x, y, w, h, size=14, bold=False, italic=False,
        color=WHITE, align=PP_ALIGN.LEFT, font="Calibri"):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = font
    return tb

def image(sl, path, x, y, w):
    return sl.shapes.add_picture(path, Inches(x), Inches(y), Inches(w))

def step(sl, num, headline, body, y, num_col=NAVY, body_col=GRAY):
    rect(sl, 6.62, y, 0.55, 0.72, fill=num_col)
    txt(sl, num, 6.62, y+0.14, 0.55, 0.44, size=16, bold=True,
        color=WHITE, align=PP_ALIGN.CENTER)
    rect(sl, 7.22, y, 5.75, 0.72,
         fill=LIGHT if num_col == NAVY else (
             RGBColor(0xFF,0xEB,0xEE) if num_col == RED else YELLOW),
         line=RGBColor(0xCC,0xCC,0xCC), lw=Pt(0.4))
    txt(sl, headline, 7.38, y+0.05, 5.5, 0.28, size=13, bold=True, color=NAVY)
    txt(sl, body,     7.38, y+0.36, 5.5, 0.30, size=11.5, color=body_col, italic=True)

# ── Slide ────────────────────────────────────────────────────────────────────
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)

# Header
rect(s, 0, 0, 13.33, 1.05, fill=NAVY)
rect(s, 0, 1.05, 13.33, 0.06, fill=ACCENT)
txt(s, "ECC — Point Addition, Doubling & Why the Reverse is Impossible",
    0.32, 0.08, 11.5, 0.6, size=25, bold=True, color=WHITE)
txt(s, "secp256r1 (P-256)  |  same curve as TLS 1.3  |  ECDLP = one-way trapdoor",
    0.32, 0.65, 12.5, 0.35, size=12, color=ACCENT, italic=True)

# ── Two curve diagrams side by side ─────────────────────────────────────────
image(s, '/tmp/ecc_pq.png', x=0.32, y=1.20, w=3.10)
image(s, '/tmp/ecc_pp.png', x=3.48, y=1.20, w=3.10)

# Divider between diagrams and explanation
rect(s, 6.55, 1.22, 0.05, 6.0, fill=RGBColor(0xCC,0xDD,0xFF))

# ── Step-by-step explanation (right column) ──────────────────────────────────
txt(s, "How to explain this:", 6.62, 1.22, 6.38, 0.3,
    size=11, bold=True, color=NAVY, italic=True)

step(s, "①",
     "P + Q  (two different points)",
     "Draw SECANT line → hits curve at R' → reflect over x-axis → P+Q",
     y=1.55, num_col=NAVY)

step(s, "②",
     "P + P  (same point — tricky!)",
     "Can't draw line through 1 point → use TANGENT (limit of secant as Q→P) → 2P",
     y=2.35, num_col=NAVY)

step(s, "③",
     "k × G = repeated additions (double-and-add)",
     "2G=tangent ①② , 3G=line through 2G,G ①  — any k in ~256 steps → fast",
     y=3.15, num_col=RGBColor(0x1B, 0x5E, 0x20))

step(s, "④",
     "Why can't you find k from Q?  (ECDLP)",
     "mod p (78-digit prime) scatters points randomly — no pattern, no shortcut",
     y=3.95, num_col=RED, body_col=RED)

step(s, "⑤",
     "2¹²⁸ trials needed — computationally impossible",
     "Even all computers on Earth running forever cannot brute-force k from Q",
     y=4.75, num_col=RED, body_col=RED)

# ── Bottom strip: in your code ───────────────────────────────────────────────
rect(s, 0.32, 5.75, 12.68, 1.58, fill=DARK_BG,
     line=ACCENT, lw=Pt(1))
rect(s, 0.32, 5.75, 12.68, 0.30, fill=NAVY)
txt(s, "In your code  (src/nrf/nnrf-handler.c + src/amf/sbi-path.c)",
    0.48, 5.78, 12.0, 0.26, size=10, bold=True, color=ACCENT, font="Consolas")

cols = [
    ("k  =  g_nrf_privkey",  "32 bytes  from /dev/urandom",           "stays in NRF only",         GREEN),
    ("Q  =  g_nrf_pubkey",   "33 bytes  compressed point  (1+32)",    "shared with AMF and SCP",   ACCENT),
    ("ecdsa_verify(Q, h, s)", "AMF has Q  — can CHECK signature",      "CANNOT forge  (needs k)",   RGBColor(0xFF,0xA7,0x26)),
]
for i, (code, desc, note, col) in enumerate(cols):
    bx = 0.48 + i * 4.18
    txt(s, code, bx, 6.10, 4.0, 0.28, size=11, bold=True, color=col, font="Consolas")
    txt(s, desc, bx, 6.38, 4.0, 0.24, size=10,  color=WHITE, font="Consolas")
    txt(s, note, bx, 6.62, 4.0, 0.22, size=9.5, color=RGBColor(0x88,0xAA,0xCC), font="Consolas", italic=True)

out = "/home/akansha/open5gs/ecc_visual.pptx"
prs.save(out)
print(f"Saved: {out}")
