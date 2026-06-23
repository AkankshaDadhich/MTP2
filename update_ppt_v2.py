#!/usr/bin/env python3
"""
update_ppt_v2.py
Add 6 new diagram slides + animations to thesis_presentation_ISRDC_Final.pptx
Output: thesis_presentation_FINAL_v2.pptx  (35 slides)

New slides inserted at:
  pos  3  — 5G Network Slicing Types (eMBB / URLLC / mMTC) animated
  pos  4  — Testbed Topology (fig_testbed.png)
  pos  9  — Attack Sequence Diagram (fig_attack_sequence.png)
  pos 20  — Defense Flow Diagram (fig_defense_sequence.png)
  pos 21  — Token Anatomy (fig_token_anatomy.png)
  pos 29  — CPU Overhead + UE Timeline charts
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn, nsmap
from lxml import etree
import copy, os

SRC = "/home/akansha/open5gs/thesis_presentation_ISRDC_Final.pptx"
OUT = "/home/akansha/open5gs/thesis_presentation_FINAL_v2.pptx"
FIG = "/home/akansha/open5gs/paper"
SS  = "/home/akansha/open5gs/ss"

# ── colours ───────────────────────────────────────────────────────────────────
BLUE    = RGBColor(0x1A, 0x47, 0x7B)
LBLUE   = RGBColor(0x29, 0x80, 0xB9)
RED     = RGBColor(0xC0, 0x39, 0x2B)
GREEN   = RGBColor(0x1E, 0x84, 0x49)
ORANGE  = RGBColor(0xD3, 0x54, 0x00)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
CYAN    = RGBColor(0x00, 0xBC, 0xD4)
DARK    = RGBColor(0x0D, 0x1B, 0x2E)   # slide background
LGREY   = RGBColor(0xEC, 0xF0, 0xF1)
PURPLE  = RGBColor(0x7D, 0x3C, 0x98)

prs = Presentation(SRC)
SW  = prs.slide_width
SH  = prs.slide_height

# Blank layout (index 6 is usually blank)
BLANK_LAYOUT = prs.slide_layouts[6]

# ── helpers ───────────────────────────────────────────────────────────────────

def _move_slide(prs, old_idx, new_idx):
    """Move slide from old_idx to new_idx in the presentation."""
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    slide_elem = slides[old_idx]
    xml_slides.remove(slide_elem)
    xml_slides.insert(new_idx, slide_elem)

def _add_blank_at(prs, pos):
    """Add a blank slide and move it to pos (0-based)."""
    slide = prs.slides.add_slide(BLANK_LAYOUT)
    _move_slide(prs, len(prs.slides)-1, pos)
    # Return reference
    return prs.slides[pos]

def _bg(slide):
    """Set slide background to dark navy."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = DARK

def _rect(slide, x, y, w, h, fill_color, alpha=None, behind=False):
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    shape = slide.shapes.add_shape(1, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    if alpha is not None:
        sp = shape._element
        sf = sp.find('.//' + qn('a:solidFill'))
        if sf is not None:
            srgb = sf.find(qn('a:srgbClr'))
            if srgb is not None:
                ae = etree.SubElement(srgb, qn('a:alpha'))
                ae.set('val', str(int(alpha * 1000)))
    if behind:
        sp = shape._element
        spTree = sp.getparent()
        spTree.remove(sp)
        spTree.insert(2, sp)
    return shape

def _txt(slide, text, x, y, w, h, size=18, bold=False, color=WHITE,
         align=PP_ALIGN.LEFT, wrap=True):
    txb = slide.shapes.add_textbox(x, y, w, h)
    tf  = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = "Calibri"
    r.font.color.rgb = color
    return txb

def _title_bar(slide, title, subtitle=""):
    """Standard ISRDC title + subtitle bar."""
    HDR_H = Emu(int(0.28 * 914400))
    FTR_H = Emu(int(0.30 * 914400))
    FTR_T = SH - FTR_H

    # Header
    _rect(slide, 0, 0, SW, HDR_H, BLUE, behind=True)
    _txt(slide, "ISRDC  |  CSE, IIT BOMBAY",
         SW - Inches(2.6), Emu(int(0.03*914400)), Inches(2.5), HDR_H,
         size=9, color=WHITE, align=PP_ALIGN.RIGHT)

    # Title
    _txt(slide, title,
         Inches(0.3), HDR_H + Emu(int(0.05*914400)),
         SW - Inches(0.6), Inches(0.55),
         size=24, bold=True, color=WHITE)
    if subtitle:
        _txt(slide, subtitle,
             Inches(0.3), HDR_H + Inches(0.65),
             SW - Inches(0.6), Inches(0.35),
             size=13, bold=False, color=CYAN)

    # Footer
    _rect(slide, 0, FTR_T, SW, FTR_H, BLUE)
    _txt(slide, "ISRDC, CSE,  IIT BOMBAY",
         Inches(0.15), FTR_T + Emu(int(0.03*914400)),
         Inches(5), FTR_H, size=10, bold=True, color=WHITE)
    return HDR_H + Inches(1.05), FTR_T

def _img(slide, path, x, y, w, h):
    if os.path.exists(path):
        return slide.shapes.add_picture(path, x, y, w, h)
    return None

def _bullet_box(slide, items, x, y, w, h, title="", title_color=CYAN,
                bullet_size=14, title_size=16):
    """Add a card with title + bullet points."""
    _rect(slide, x, y, w, h, RGBColor(0x15, 0x2A, 0x45))
    cy = y + Emu(int(0.08*914400))
    if title:
        _txt(slide, title, x+Inches(0.15), cy, w-Inches(0.3), Inches(0.4),
             size=title_size, bold=True, color=title_color)
        cy += Inches(0.42)
    for item in items:
        _txt(slide, f"▸  {item}", x+Inches(0.15), cy, w-Inches(0.3), Inches(0.35),
             size=bullet_size, color=WHITE)
        cy += Inches(0.33)

def _note(slide, text):
    """Set speaker notes."""
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text

# ── ANIMATION HELPERS ─────────────────────────────────────────────────────────

def _get_shape_id(shape):
    return shape._element.get('id') or shape._element.find('.//' + qn('p:cNvPr')).get('id')

def _add_appear_animations(slide, shapes, auto_after_ms=None):
    """
    Add click-to-appear entrance animations for a list of shapes.
    shapes = list of pptx shape objects
    """
    if not shapes:
        return

    # Collect IDs
    ids = []
    for sh in shapes:
        nv = sh._element.find('.//' + qn('p:cNvPr'))
        if nv is not None:
            ids.append(nv.get('id'))

    if not ids:
        return

    # Build animation XML
    ctn_id = [10]
    def nid():
        ctn_id[0] += 1
        return str(ctn_id[0])

    NS = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" ' \
         'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' \
         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'

    click_effects = []
    bld_items = []
    grp = 0

    for spid in ids:
        grp += 1
        cid1 = nid(); cid2 = nid(); cid3 = nid(); cid4 = nid(); cid5 = nid()
        delay = "0" if auto_after_ms is None else str(auto_after_ms)
        trigger = '<p:cond delay="indefinite"/>' if auto_after_ms is None else f'<p:cond delay="{delay}"/>'

        click_effects.append(f"""
        <p:par>
          <p:cTn id="{cid1}" fill="hold">
            <p:stCondLst>{trigger}</p:stCondLst>
            <p:childTnLst>
              <p:par>
                <p:cTn id="{cid2}" fill="hold">
                  <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                  <p:childTnLst>
                    <p:par>
                      <p:cTn id="{cid3}" presetID="1" presetClass="entr" presetSubtype="0"
                             fill="hold" grpId="{grp}" nodeType="clickEffect">
                        <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                        <p:childTnLst>
                          <p:set>
                            <p:cBhvr>
                              <p:cTn id="{cid4}" dur="1" fill="hold"/>
                              <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                              <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
                            </p:cBhvr>
                            <p:to><p:strVal val="visible"/></p:to>
                          </p:set>
                        </p:childTnLst>
                      </p:cTn>
                    </p:par>
                  </p:childTnLst>
                </p:cTn>
              </p:par>
            </p:childTnLst>
          </p:cTn>
        </p:par>""")
        bld_items.append(f'<p:bldP spid="{spid}" grpId="{grp}" uiExpand="1" build="p"/>')

    timing_xml = f"""<p:timing
      xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
  <p:tnLst>
    <p:par>
      <p:cTn id="1" dur="indefinite" restart="whenNotActive" nodeType="tmRoot">
        <p:childTnLst>
          <p:seq concurrent="1" nextAc="seek">
            <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
              <p:childTnLst>{"".join(click_effects)}</p:childTnLst>
            </p:cTn>
            <p:prevCondLst>
              <p:cond evt="onPrev" delay="0"><p:tn/></p:cond>
            </p:prevCondLst>
          </p:seq>
        </p:childTnLst>
      </p:cTn>
    </p:par>
  </p:tnLst>
  <p:bldLst>{"".join(bld_items)}</p:bldLst>
</p:timing>"""

    try:
        timing_elem = etree.fromstring(timing_xml)
        sld = slide._element
        old = sld.find(qn('p:timing'))
        if old is not None:
            sld.remove(old)
        sld.append(timing_elem)
    except Exception as e:
        print(f"  [warn] animation XML error: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# BUILD SLIDES
# ══════════════════════════════════════════════════════════════════════════════

# ─── SLIDE A: 5G Network Slicing Types ───────────────────────────────────────
def make_5g_types_slide():
    sl = _add_blank_at(prs, 2)   # insert at position 2 (after outline)
    _bg(sl)
    top, ftr = _title_bar(sl,
        "5G Network Slicing — Three Slice Types",
        "One physical infrastructure, three virtual networks, each with different QoS guarantees")

    y0 = top
    bw = (SW - Inches(0.8)) // 3
    bh = ftr - y0 - Inches(0.15)

    # eMBB box
    shapes_to_animate = []
    b1 = _rect(sl, Inches(0.3), y0, bw, bh, RGBColor(0x1A, 0x47, 0x7B))
    shapes_to_animate.append(b1)
    _txt(sl, "eMBB", Inches(0.3), y0+Inches(0.15), bw, Inches(0.5),
         size=22, bold=True, color=CYAN, align=PP_ALIGN.CENTER)
    _txt(sl, "Enhanced Mobile\nBroadband",
         Inches(0.3), y0+Inches(0.65), bw, Inches(0.5),
         size=13, color=WHITE, align=PP_ALIGN.CENTER)
    items_embb = [
        "Peak throughput: 20 Gbps DL",
        "Use: 4K/8K video streaming",
        "Use: AR/VR headsets",
        "Use: Fixed wireless access",
        "Latency: 4 ms (relaxed)",
        "KPI: High throughput",
    ]
    cy = y0 + Inches(1.25)
    for item in items_embb:
        _txt(sl, f"• {item}", Inches(0.45), cy, bw-Inches(0.3), Inches(0.32),
             size=12.5, color=WHITE)
        cy += Inches(0.31)

    # URLLC box
    b2 = _rect(sl, Inches(0.3) + bw + Inches(0.1), y0, bw, bh, RGBColor(0x8B, 0x00, 0x00))
    shapes_to_animate.append(b2)
    x2 = Inches(0.3) + bw + Inches(0.1)
    _txt(sl, "URLLC", x2, y0+Inches(0.15), bw, Inches(0.5),
         size=22, bold=True, color=RGBColor(0xFF, 0x80, 0x80), align=PP_ALIGN.CENTER)
    _txt(sl, "Ultra-Reliable Low\nLatency Comm.",
         x2, y0+Inches(0.65), bw, Inches(0.5),
         size=13, color=WHITE, align=PP_ALIGN.CENTER)
    items_urllc = [
        "Latency: < 1 ms E2E",
        "Reliability: 99.9999%",
        "Use: Autonomous vehicles",
        "Use: Remote surgery",
        "Use: Industrial robots",
        "KPI: Ultra-low latency",
    ]
    cy = y0 + Inches(1.25)
    for item in items_urllc:
        _txt(sl, f"• {item}", x2+Inches(0.15), cy, bw-Inches(0.3), Inches(0.32),
             size=12.5, color=WHITE)
        cy += Inches(0.31)

    # mMTC box
    b3 = _rect(sl, Inches(0.3) + 2*(bw + Inches(0.1)), y0, bw, bh, RGBColor(0x1E, 0x60, 0x35))
    shapes_to_animate.append(b3)
    x3 = Inches(0.3) + 2*(bw + Inches(0.1))
    _txt(sl, "mMTC", x3, y0+Inches(0.15), bw, Inches(0.5),
         size=22, bold=True, color=RGBColor(0x80, 0xFF, 0x80), align=PP_ALIGN.CENTER)
    _txt(sl, "massive Machine\nType Comm.",
         x3, y0+Inches(0.65), bw, Inches(0.5),
         size=13, color=WHITE, align=PP_ALIGN.CENTER)
    items_mmtc = [
        "Device density: 10⁶/km²",
        "Battery life: 10+ years",
        "Use: Smart city sensors",
        "Use: Agricultural IoT",
        "Use: Logistics tracking",
        "KPI: Density + battery",
    ]
    cy = y0 + Inches(1.25)
    for item in items_mmtc:
        _txt(sl, f"• {item}", x3+Inches(0.15), cy, bw-Inches(0.3), Inches(0.32),
             size=12.5, color=WHITE)
        cy += Inches(0.31)

    # Bottom note
    note_y = ftr - Inches(0.42)
    note = _rect(sl, Inches(0.3), note_y, SW-Inches(0.6), Inches(0.32),
                 RGBColor(0xD3, 0x54, 0x00), alpha=80)
    _txt(sl, "⚠  Our attack targets a shared AMF — one rogue NF in ANY slice can disrupt ALL slices via OCI poisoning",
         Inches(0.45), note_y+Emu(30000), SW-Inches(0.9), Inches(0.32),
         size=12, bold=True, color=WHITE)

    _add_appear_animations(sl, shapes_to_animate)
    _note(sl, """EXAMINER EXPLANATION — Network Slicing Types:

"5G introduced network slicing: a single physical infrastructure is divided into multiple virtual networks, each optimized for a specific use case.

eMBB — Enhanced Mobile Broadband: This is what most people think of as '5G'. It delivers very high throughput — up to 20 Gbps — for use cases like 4K/8K video streaming, AR/VR, and fixed wireless access. Latency is relaxed at around 4ms.

URLLC — Ultra-Reliable Low Latency Communications: This slice is designed for mission-critical applications. It provides end-to-end latency below 1ms with 99.9999% reliability. Use cases include autonomous vehicles, remote surgery, and industrial robotics. The key requirement is that packets must arrive on time, every time.

mMTC — Massive Machine Type Communications: This slice handles billions of IoT devices — smart city sensors, agricultural monitors, logistics trackers. These devices send very small amounts of data but there can be a million of them per square kilometer. Battery life of 10+ years is required.

The critical point for our work: the AMF (Access and Mobility Function) is SHARED across all three slice types. This is what makes the OCI poisoning attack dangerous — one compromised NF in the mMTC slice can disrupt the URLLC slice through a single HTTP header."
""")
    return sl

# ─── SLIDE B: Testbed Topology ────────────────────────────────────────────────
def make_testbed_slide():
    sl = _add_blank_at(prs, 4)   # after existing SBA slide (now at pos 4)
    _bg(sl)
    top, ftr = _title_bar(sl,
        "Testbed Topology — Our Lab Setup",
        "Open5GS v2.7.6 + UERANSIM on a single Ubuntu 24.04 VM, loopback SBA")

    img = _img(sl, os.path.join(FIG, "fig_testbed.png"),
               Inches(0.3), top, SW - Inches(0.6), ftr - top - Inches(0.1))

    _note(sl, """EXAMINER EXPLANATION — Testbed:

"We built our entire testbed on a single workstation running Ubuntu 24.04. All Open5GS network functions — NRF, AMF, SMF-A, SMF-B, UPF, AUSF, UDM — run as separate Linux processes communicating over the loopback interface using the 5G Service-Based Architecture (HTTP/2 REST APIs).

UERANSIM simulates both the gNB (base station) and multiple UEs (user equipment / mobile phones).

We have TWO SMFs:
- SMF-A at 127.0.0.4: legitimate SMF serving Slice A (SD=000001)
- SMF-B at 127.0.0.24: rogue SMF authorized only for Slice B (SD=000002)

The AMF and NRF are shared by both slices. This is exactly the real-world multi-tenant scenario where different operators or services share core infrastructure.

This testbed accurately models a 5G SA (Standalone) deployment. All results we measured are real timings from actual Open5GS code, not simulations or theoretical calculations."
""")
    return sl

# ─── SLIDE C: Attack Sequence Diagram ────────────────────────────────────────
def make_attack_seq_slide():
    sl = _add_blank_at(prs, 9)   # after attack steps slide
    _bg(sl)
    top, ftr = _title_bar(sl,
        "OCI Poisoning — Step-by-Step Sequence",
        "From normal UE connectivity → forged OCI injection → complete slice denial")

    img = _img(sl, os.path.join(FIG, "fig_attack_sequence.png"),
               Inches(0.3), top, SW - Inches(0.6), ftr - top - Inches(0.1))

    _note(sl, """EXAMINER EXPLANATION — Attack Sequence:

"This diagram shows the exact sequence of messages during the attack.

STEP 1 (Normal flow — grey): A UE registers and connects to Slice A through the gNB → AMF → SMF-A chain. This works perfectly. The UE gets a PDU session and can send/receive data.

STEP 2 (Attack begins — red): SMF-B, which is authorized only for Slice B, sends an HTTP 200 response that includes a crafted 3gpp-Sbi-Oci header. This header falsely claims that Slice A (SD=000001) is 100% overloaded. The AMF receives this and blindly stores the throttle state — there is no authentication on OCI in the baseline 3GPP specification.

STEP 3 (Impact): Any new UE that tries to connect to Slice A now gets rejected by the AMF BEFORE the AMF even contacts SMF-A. The rejection reason is NAS Cause #92 — INSUFFICIENT_USER_PLANE_RESOURCES — which is identical to a real UPF failure, making the attack stealthy.

The key insight: the AMF treats OCI from ANY registered NF as authoritative for ANY slice. The S-NSSAI in the OCI is self-declared by the sender — there is no cross-check."
""")
    return sl

# ─── SLIDE D: Defense Flow Diagram ───────────────────────────────────────────
def make_defense_seq_slide():
    sl = _add_blank_at(prs, 21)  # after AMF 9-step slide
    _bg(sl)
    top, ftr = _title_bar(sl,
        "ECDSA Scope-Token Defense — Complete Flow",
        "NRF signs token at registration → SMF carries it → AMF verifies 9 steps")

    img = _img(sl, os.path.join(FIG, "fig_defense_sequence.png"),
               Inches(0.3), top, SW - Inches(0.6), ftr - top - Inches(0.1))

    _note(sl, """EXAMINER EXPLANATION — Defense Flow:

"This diagram shows the complete flow of our ECDSA Scope-Token defense.

STEP 1 (Token issuance — green): When SMF-A registers with the NRF, the NRF checks the operator-controlled nssf_policy file. SMF-A at 127.0.0.4 IS in the policy for SD=000001, so the NRF generates an ECDSA-signed token and returns it in a Nrf-Scope-Token header. SMF-A stores this token.

STEP 2 (Attack attempt — red): SMF-B at 127.0.0.24 tries to get a token for SD=000001. The NRF checks nssf_policy: SMF-B is only authorized for SD=000002. The NRF returns 403 Forbidden. SMF-B has no valid token for the victim slice.

STEP 3 (Scope escalation attempt): SMF-B tries a different approach — it uses its own valid token (for SD=000002) but attaches it to a forged OCI claiming SD=000001. This is the scope escalation attack. The AMF runs the 9-step verification. Step 9 compares token.sd with OCI.sd — they don't match. The OCI is dropped in ~1.6ms.

STEP 4 (Result): Legitimate UEs continue connecting normally through SMF-A, whose valid token passes all 9 steps.

The key property: the nssf_policy file is written by the network OPERATOR and stored on the NRF. No SMF can modify it by changing its own registration."
""")
    return sl

# ─── SLIDE E: Token Anatomy ───────────────────────────────────────────────────
def make_token_anatomy_slide():
    sl = _add_blank_at(prs, 23)  # after defense format slide
    _bg(sl)
    top, ftr = _title_bar(sl,
        "Scope-Token Anatomy — 195 Bytes",
        "Pipe-delimited ASCII | SHA-256 payload | secp256r1 P-256 ECDSA signature")

    # Token anatomy figure (top half)
    img_h = (ftr - top - Inches(0.15)) * 0.45
    img = _img(sl, os.path.join(FIG, "fig_token_anatomy.png"),
               Inches(0.3), top, SW - Inches(0.6), img_h)

    # Explanation boxes (bottom half)
    by = top + img_h + Inches(0.15)
    bh = ftr - by - Inches(0.1)
    bw = (SW - Inches(0.8)) / 3

    fields = [
        ("Payload Fields (67 B)", [
            "UUID: 36 chars — binds to NF instance",
            "SST: slice type (1 = eMBB)",
            "SD: 6-hex slice differentiator",
            "DNN: data network name",
            "Expiry: Unix timestamp (10 digits)",
        ], BLUE),
        ("ECDSA Signature (128 B)", [
            "SHA-256 hash of payload = 32 bytes",
            "ecdsa_sign(NRF_privkey, hash)",
            "Output: 64 bytes = 128 hex chars",
            "Cannot be forged without NRF key",
            "Verified with NRF public key",
        ], RGBColor(0x7D, 0x3C, 0x98)),
        ("Why This Design", [
            "No OpenSSL dependency — micro-ecc",
            "Pure C, ~1500 lines, <2KB binary",
            "Hex encoding safe in HTTP headers",
            "Simple C parsing: strtok on '|'",
            "Expiry checked first — fast reject",
        ], RGBColor(0x1E, 0x60, 0x35)),
    ]

    anims = []
    for i, (title, items, color) in enumerate(fields):
        bx = Inches(0.3) + i * (bw + Inches(0.1))
        b = _rect(sl, bx, by, bw, bh, color)
        anims.append(b)
        _txt(sl, title, bx+Inches(0.12), by+Inches(0.1), bw-Inches(0.24), Inches(0.38),
             size=13, bold=True, color=WHITE)
        cy = by + Inches(0.52)
        for item in items:
            _txt(sl, f"• {item}", bx+Inches(0.12), cy, bw-Inches(0.24), Inches(0.3),
                 size=11.5, color=WHITE)
            cy += Inches(0.29)

    _add_appear_animations(sl, anims)
    _note(sl, """EXAMINER EXPLANATION — Token Format:

"The Scope-Token is a pipe-delimited ASCII string of 195 characters total.

Structure: nf_id | sst | sd | dnn | expiry | ecdsa_sig

The payload part is: UUID (36 chars) | SST | SD (6 hex chars) | DNN | expiry timestamp.

The signature is computed as: ECDSA_sign(NRF_private_key, SHA-256(payload)).

The SHA-256 hash is 32 bytes. The ECDSA signature on P-256/secp256r1 is 64 bytes, which we encode as 128 hexadecimal characters.

Design choices:
- ASCII pipe-delimited: easy to parse in C with strtok, safe in HTTP headers without escaping
- Hex encoding: avoids base64 dependencies, 100% printable
- micro-ecc library: ~1500 lines of pure portable C, no OpenSSL dependency, compiles in Open5GS build system with a single Makefile change
- Expiry checked BEFORE ECDSA: fast-fail path for replayed expired tokens costs only ~313ns

The full 3gpp-Sbi-Oci header with this token grows from 201 bytes to 410 bytes — a 2× increase that translates to ~112 bps per SMF, negligible on any backhaul."
""")
    return sl

# ─── SLIDE F: CPU Overhead + UE Timeline ─────────────────────────────────────
def make_cpu_ue_slide():
    sl = _add_blank_at(prs, 30)  # after latency results
    _bg(sl)
    top, ftr = _title_bar(sl,
        "CPU Overhead & UE Impact — Defense is Negligible",
        "0.10% extra CPU | ECDSA runs in 1.6ms per 15s OCI window — imperceptible to users")

    mid = SW // 2
    img_w = mid - Inches(0.4)
    img_h = ftr - top - Inches(0.1)

    _img(sl, os.path.join(FIG, "fig_cpu_overhead.png"),
         Inches(0.3), top, img_w, img_h)
    _img(sl, os.path.join(FIG, "fig2_cdf_timeline.png"),
         mid + Inches(0.1), top, img_w, img_h)

    _note(sl, """EXAMINER EXPLANATION — CPU and UE Impact:

"We measured two practical overhead dimensions.

LEFT — CPU Overhead:
Using pidstat -u 1 for 30 seconds in three states:
- Idle (no attack): 0.00% CPU — AMF is sleeping in epoll_wait
- Under attack, no defense: 0.13% CPU — OCI parsing and hashtable update
- Under attack, ECDSA defense: 0.23% CPU — adds 0.10 percentage points

The ECDSA verify call takes ~1.6ms and runs once per 15-second OCI validity window. Amortized: 1.6ms / 15000ms = 0.011% per event. Even at 1 Hz flooding it is 0.16% — negligible on a 24-core server.

RIGHT — UE Timeline:
Normal operation (top): UE registration takes 91ms, PDU session establishment takes 494ms, total 585ms to full connectivity.

Under attack (bottom): UE registers in 18ms but the PDU session is rejected after 217ms with NAS Cause #92. The UE never gets connectivity.

The attacker achieves 100% denial of service to the victim slice with a single HTTP header, and the attack is completely invisible to standard network monitoring because the rejection reason looks like a real UPF resource failure."
""")
    return sl


# ══════════════════════════════════════════════════════════════════════════════
# EXECUTE
# ══════════════════════════════════════════════════════════════════════════════

print("Building slides...")
sl_a = make_5g_types_slide()
print(f"  ✓ Slide: 5G Types (pos 3)")
sl_b = make_testbed_slide()
print(f"  ✓ Slide: Testbed Topology (pos 5)")
sl_c = make_attack_seq_slide()
print(f"  ✓ Slide: Attack Sequence (pos 10)")
sl_d = make_defense_seq_slide()
print(f"  ✓ Slide: Defense Flow (pos 22)")
sl_e = make_token_anatomy_slide()
print(f"  ✓ Slide: Token Anatomy (pos 24)")
sl_f = make_cpu_ue_slide()
print(f"  ✓ Slide: CPU + UE Timeline (pos 31)")

print(f"\nTotal slides: {len(prs.slides)}")
prs.save(OUT)
print(f"Saved → {OUT}")
