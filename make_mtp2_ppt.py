#!/usr/bin/env python3
"""
MTP-II Final Presentation  –  ISRDC Lab, IIT Bombay template
Akanksha Dadhich  |  23M0830
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os

# ── slide size (widescreen 16:9) ──────────────────────────────────────────────
SW = Inches(13.33)
SH = Inches(7.50)

# ── template colours ──────────────────────────────────────────────────────────
BLUE  = RGBColor(0x2E, 0x5A, 0x87)   # header / footer
GOLD  = RGBColor(0xFF, 0xBF, 0x00)   # slide title
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
RED   = RGBColor(0xCC, 0x22, 0x22)
FONT  = "Calibri"

# ── image paths ───────────────────────────────────────────────────────────────
SS  = "/home/akansha/open5gs/ss"
PLT = "/home/akansha/open5gs"
IMGS = {
    "attack":    f"{SS}/stage1_attack.png",
    "rejected":  f"{SS}/stage1_rejected_Ss.png",
    "oracle1":   f"{SS}/Oracle_defense.png",
    "oracle2":   f"{SS}/oracle_defense2.png",
    "poison":    f"{SS}/nrf poisoning.png",
    "solution":  f"{SS}/solution.png",
    "token_ask": f"{SS}/token_ask.png",
    "s41":       f"{SS}/stage4.1.png",
    "s42":       f"{SS}/stage4.2.png",
    "fig1":      f"{PLT}/fig1_latency_bytes.png",
    "fig2":      f"{PLT}/fig2_cdf_timeline.png",
    "overhead":  f"{PLT}/oci_defense_overhead.png",
}

# ── low-level helpers ─────────────────────────────────────────────────────────
def _rect(slide, x, y, w, h, color):
    s = slide.shapes.add_shape(1, x, y, w, h)
    s.fill.solid();  s.fill.fore_color.rgb = color
    s.line.fill.background()

def _txt(slide, text, x, y, w, h,
         size=22, bold=False, italic=False,
         color=BLACK, align=PP_ALIGN.LEFT):
    t = slide.shapes.add_textbox(x, y, w, h)
    tf = t.text_frame;  tf.word_wrap = True
    p  = tf.paragraphs[0];  p.alignment = align
    r  = p.add_run()
    r.text = text
    r.font.size = Pt(size);  r.font.bold = bold
    r.font.italic = italic;  r.font.name = FONT
    r.font.color.rgb = color
    return t

def _frame(slide, page_num):
    _rect(slide, 0, 0, SW, Inches(1.10), BLUE)
    _rect(slide, 0, SH - Inches(0.45), SW, Inches(0.45), BLUE)
    _txt(slide, "ISRDC, CSE,  IIT BOMBAY",
         Inches(0.2), SH - Inches(0.43), Inches(5), Inches(0.38),
         size=14, bold=True, color=WHITE)
    _txt(slide, str(page_num),
         SW - Inches(0.8), SH - Inches(0.43), Inches(0.6), Inches(0.38),
         size=14, color=WHITE, align=PP_ALIGN.RIGHT)

def new_slide(prs, title, page_num):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _frame(s, page_num)
    _txt(s, title,
         Inches(0.3), Inches(0.08), Inches(12.7), Inches(0.95),
         size=36, bold=True, color=GOLD)
    return s

# content area constants
CX, CY, CW, CH = Inches(0.4), Inches(1.2), Inches(12.5), Inches(5.8)

def add_bullets(slide, items, x=CX, y=CY, w=CW, h=CH, base_size=22):
    """
    items: list of (text, level, bold, color)
      level 0 = main bullet (●)
      level 1 = sub bullet  (○)
    """
    t  = slide.shapes.add_textbox(x, y, w, h)
    tf = t.text_frame;  tf.word_wrap = True
    first = True
    for text, level, bold, col in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_before = Pt(6 if level == 0 else 3)
        r = p.add_run()
        prefix = ("➢ " if level == 0 else "     ● ")
        r.text = prefix + text
        r.font.size = Pt(base_size if level == 0 else base_size - 2)
        r.font.bold = bold;  r.font.name = FONT
        r.font.color.rgb = col or BLACK

def place_img(slide, key, left=Inches(0.5), top=Inches(1.25),
              width=Inches(12.0), height=Inches(5.5)):
    path = IMGS.get(key, "")
    if os.path.exists(path):
        slide.shapes.add_picture(path, left, top, width, height)
    else:
        _txt(slide, f"[image: {key}]", left, top,
             Inches(4), Inches(0.5), size=14, color=RED)

def two_col(slide, left_items, right_items, base_size=20):
    """Two-column bullet layout."""
    add_bullets(slide, left_items,  x=CX,              y=CY,
                w=Inches(6.0), h=CH, base_size=base_size)
    add_bullets(slide, right_items, x=Inches(6.9),     y=CY,
                w=Inches(6.0), h=CH, base_size=base_size)

# ─────────────────────────────────────────────────────────────────────────────
#  PRESENTATION
# ─────────────────────────────────────────────────────────────────────────────
prs = Presentation()
prs.slide_width  = SW
prs.slide_height = SH
n = 0

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 1 – TITLE
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = prs.slides.add_slide(prs.slide_layouts[6])
_rect(s, 0, 0, SW, Inches(2.0), BLUE)
_rect(s, 0, SH - Inches(0.45), SW, Inches(0.45), BLUE)
_txt(s, "OCI Header-Based DoS Attack in 5G",
     Inches(0.5), Inches(0.1), SW - Inches(1.0), Inches(0.95),
     size=40, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
_txt(s, "Service-Based Architecture",
     Inches(0.5), Inches(1.0), SW - Inches(1.0), Inches(0.85),
     size=34, bold=True, color=GOLD, align=PP_ALIGN.CENTER)
_txt(s, "Presenter: Akanksha Dadhich",
     Inches(4), Inches(2.4), Inches(5.5), Inches(0.5),
     size=24, bold=True, align=PP_ALIGN.CENTER)
_txt(s, "Roll No.: 23M0830",
     Inches(4), Inches(2.95), Inches(5.5), Inches(0.4),
     size=20, align=PP_ALIGN.CENTER)
_txt(s, "Guide: Prof. Virendra Singh",
     Inches(4), Inches(3.45), Inches(5.5), Inches(0.4),
     size=21, align=PP_ALIGN.CENTER)
_txt(s, "Mentor: Dr. Sarath Babu",
     Inches(4), Inches(3.90), Inches(5.5), Inches(0.4),
     size=21, align=PP_ALIGN.CENTER)
_txt(s, "MTP - II  |  ISRDC Lab, CSE, IIT Bombay",
     Inches(4), Inches(4.45), Inches(5.5), Inches(0.5),
     size=22, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
_txt(s, "ISRDC, CSE,  IIT BOMBAY",
     Inches(0.2), SH - Inches(0.43), Inches(5), Inches(0.38),
     size=14, bold=True, color=WHITE)
_txt(s, str(n), SW - Inches(0.8), SH - Inches(0.43),
     Inches(0.6), Inches(0.38), size=14, color=WHITE, align=PP_ALIGN.RIGHT)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 2 – AGENDA
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Agenda", n)
add_bullets(s, [
    ("5G Service-Based Architecture",          0, False, BLACK),
    ("NF Communication via NRF",               0, False, BLACK),
    ("OCI Header – Overload Control Info",     0, False, BLACK),
    ("Cross-Slice OCI Poisoning Attack",       0, True,  BLUE),
    ("Stage 1: Oracle Defense",                0, False, BLACK),
    ("Oracle Bypass: NRF Profile Poisoning",   0, True,  RED),
    ("Stage 2: ECDSA Scope-Token Defense",     0, False, BLACK),
    ("Open5GS Expiry Bug Discovery",           0, False, BLACK),
    ("Evaluation & Results",                   0, False, BLACK),
    ("Conclusion & Future Work",               0, False, BLACK),
], base_size=24)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 3 – 5G SBA
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "5G Service Based Architecture (SBA)", n)
add_bullets(s, [
    ("All NFs communicate over HTTP/2 REST APIs – no proprietary signaling", 0, False, BLACK),
    ("NRF is the central registry: every NF registers here at startup",       0, False, BLACK),
    ("AMF: handles UE registration, mobility, and PDU session setup",         0, False, BLACK),
    ("SMF: manages data sessions; controls UPF via PFCP",                     0, False, BLACK),
    ("NRF: service discovery + OAuth 2.0 access token issuance",              0, False, BLACK),
    ("Each NF exposes a named API  (e.g. Nsmf_PDUSession, Nnrf_NFManagement)", 0, False, BLACK),
    ("TLS + OAuth 2.0 tokens protect request authorization …",                0, False, BLACK),
    ("… but response-side headers are unauthenticated", 0, True, RED),
], base_size=22)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 4 – NF COMMUNICATION
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Communication between NFs via NRF", n)
add_bullets(s, [
    ("NF Service Consumer registers with NRF at startup", 0, False, BLACK),
    ("To call another NF, it first requests an access token:",                0, False, BLACK),
    ("  POST /oauth2/token  →  NRF returns signed JWT",                       1, False, BLACK),
    ("JWT carries: nfInstanceId, allowedNssais, scope, issuer=NRF",           1, False, BLACK),
    ("Consumer includes token in Authorization header of every request",       0, False, BLACK),
    ("Producer NF verifies the token before serving the request",              0, False, BLACK),
    ("This protects the REQUEST side – but not what the NF puts in responses", 0, True, RED),
    ("OCI is a response header – access tokens do not cover it",               0, True, RED),
], base_size=22)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 5 – NETWORK SLICING
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Network Slicing & S-NSSAI", n)
two_col(s,
    left_items=[
        ("Each slice has an S-NSSAI identifier",          0, True,  BLUE),
        ("SST (1 byte): service type",                     1, False, BLACK),
        ("1 = eMBB  |  2 = URLLC  |  3 = MIoT",          1, False, BLACK),
        ("SD (3 bytes hex): differentiator",               1, False, BLACK),
        ("e.g.  sd=000001  vs  sd=000002",                 1, False, BLACK),
        ("SMF registers with NRF listing its slices",      0, False, BLACK),
        ("smfInfo.sNssaiSmfInfoList: [(sst,sd,dnn), …]",  1, False, BLACK),
        ("AMF uses NRF discovery to select correct SMF",   0, False, BLACK),
    ],
    right_items=[
        ("Our testbed – two slices:",                      0, True,  BLUE),
        ("Slice A:  sst=1, sd=000001",                     1, False, BLACK),
        ("Served by SMF-A  (127.0.0.4)",                   1, False, BLACK),
        ("Legitimate, operator-deployed",                  1, False, BLACK),
        ("Slice B:  sst=1, sd=000002",                     1, False, RED),
        ("Served by SMF-B  (127.0.0.24)",                  1, False, RED),
        ("Attacker-controlled rogue NF",                   1, True,  RED),
    ],
)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 6 – OCI HEADER
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "3gpp-Sbi-Oci: Overload Control Info", n)
add_bullets(s, [
    ("Defined in 3GPP TS 29.500 §5.2.3.2.9",                                         0, False, BLACK),
    ("SMF includes this header in HTTP responses when it is overloaded",              0, False, BLACK),
    ("AMF reads it and throttles new PDU session requests for that slice",            0, False, BLACK),
    ("Fields:", 0, True, BLUE),
    ("max-rr (Overload-Reduction-Metric):  0–100%  how much to reduce traffic",      1, False, BLACK),
    ("ovalidity (Period-of-Validity):  seconds this OCI stays valid",                 1, False, BLACK),
    ("s-nssai: the slice this OCI applies to  {\"sst\":1, \"sd\":\"000001\"}",        1, False, BLACK),
    ("nf-instance-id:  UUID of sender",                                               1, False, BLACK),
    ("Example:", 0, True, BLUE),
    ("3gpp-Sbi-Oci: max-rr=100;ovalidity=15;s-nssai={\"sst\":1,\"sd\":\"000001\"};nf-instance-id=<UUID>",
                                                                                       1, False, RGBColor(0,100,0)),
    ("No spec requirement to verify the sender is authorized for that slice", 0, True, RED),
], base_size=20)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 7 – ATTACK OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Cross-Slice OCI Poisoning – Objective", n)
add_bullets(s, [
    ("Goal: deny service on Slice A without attacking Slice A directly",      0, True,  RED),
    ("Attacker controls SMF-B – legitimately registered for Slice B",         0, False, BLACK),
    ("No special position needed – no packet injection, no MITM",             0, False, BLACK),
    ("Attack steps:", 0, True, BLUE),
    ("1.  UE-6 sends a PDU session request for Slice B",                       1, False, BLACK),
    ("2.  AMF contacts SMF-B  →  normal HTTP/2 exchange",                      1, False, BLACK),
    ("3.  SMF-B includes forged OCI in its response claiming 100% overload for Slice A",
                                                                                1, True,  RED),
    ("4.  AMF parses the OCI, creates throttle entry for 1:000001:internet",  1, False, BLACK),
    ("5.  All new PDU sessions on Slice A are rejected with 503",              1, True,  RED),
    ("6.  SMF-A is never contacted – it shows zero load",                      1, False, BLACK),
    ("TLS, OAuth tokens, and NRF registration all pass – nothing catches it",  0, True,  RED),
], base_size=20)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 8 – ATTACK DEMO SCREENSHOT
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Attack Demo – AMF Stores Forged OCI", n)
place_img(s, "attack", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 9 – REJECTED SESSIONS
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Attack Demo – UEs Rejected on Slice A", n)
place_img(s, "rejected", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 10 – ROOT CAUSE
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Root Cause Analysis", n)
add_bullets(s, [
    ("The 3GPP spec defines the OCI format but specifies no sender authorization check", 0, True, RED),
    ("TLS authenticates WHO is sending – not WHAT they are allowed to claim",            0, False, BLACK),
    ("OAuth tokens authorize request invocation – not response header content",          0, False, BLACK),
    ("NRF registration confirms an NF is known – not which slices it may report for",    0, False, BLACK),
    ("Gap: response-side signals (OCI) are trusted purely on channel-level auth",        0, True,  RED),
    ("Consequence:", 0, True, BLUE),
    ("Any registered NF can freeze any slice's traffic with one malicious header",       1, True,  RED),
    ("Slice isolation is violated without any software exploit",                          1, False, BLACK),
    ("Attack is hard to detect – traffic just stops, AMF logs show 'throttle active'",  1, False, BLACK),
], base_size=21)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 11 – ORACLE DEFENSE (WIPO PATENT)
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Stage 1 Defense: Oracle Check (WO 2023/038756 A1)", n)
add_bullets(s, [
    ("Proposed in WIPO patent WO 2023/038756 A1",                               0, True,  BLUE),
    ("Idea: before storing OCI, check the sender's NRF profile",                 0, False, BLACK),
    ("The AMF already caches NF profiles from NRF – use them as an oracle",     0, False, BLACK),
    ("Check steps:", 0, True, BLUE),
    ("Parse OCI → extract sender UUID and claimed S-NSSAI",                      1, False, BLACK),
    ("Look up sender's profile in local NRF cache",                              1, False, BLACK),
    ("Check sender's smfInfo.sNssaiSmfInfoList includes the claimed slice",       1, False, BLACK),
    ("Only store OCI if profile confirms the sender serves that slice",           1, True,  RGBColor(0,120,0)),
    ("Implementation: ogs_sbi_nf_instance_find() + ogs_sbi_check_smf_info_slice()", 0, False, BLACK),
    ("Deployed in src/amf/sbi-path.c  |  compile flag: ORACLE_DEFENSE_ENABLED",  0, False, BLACK),
], base_size=21)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 12 – ORACLE DEFENSE WORKING
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Oracle Defense – Naive Attack Blocked", n)
place_img(s, "oracle1", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 13 – ORACLE RESULT
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Oracle Defense – Sessions Continue Normally", n)
place_img(s, "oracle2", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 14 – ORACLE BYPASS
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Oracle Bypass: NRF Profile Poisoning", n)
add_bullets(s, [
    ("The NRF accepts whatever a NF submits as its profile – no validation",       0, True,  RED),
    ("Bypass: SMF-B re-registers with expanded smfInfo claiming sd=000001 also",  0, True,  RED),
    ("The NRF accepts the update – profile now includes victim slice",             0, False, BLACK),
    ("AMF refreshes its cache – SMF-B profile now shows sd=000001",               0, False, BLACK),
    ("SMF-B sends the forged OCI again – oracle check now passes!",               0, True,  RED),
    ("Why the oracle fails:", 0, True, BLUE),
    ("It checks the NRF profile – which is self-reported by the NF itself",       1, False, BLACK),
    ("The profile represents what the NF CLAIMS, not what the operator AUTHORIZES",1, True, RED),
    ("Any attacker who thinks to expand their profile bypasses the check",         1, False, BLACK),
], base_size=21)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 15 – NRF POISONING SCREENSHOT
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "NRF Profile Poisoning – Bypass Demonstrated", n)
place_img(s, "poison", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 16 – SOLUTION OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Stage 2 Defense: ECDSA Scope-Token – Overview", n)
place_img(s, "solution", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 17 – WHY ECDSA
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Why ECDSA P-256 (secp256r1)?", n)
two_col(s,
    left_items=[
        ("What we need:",                          0, True,  BLUE),
        ("Operator-controlled authorization",       1, False, BLACK),
        ("Unforgeable without NRF private key",    1, False, BLACK),
        ("Bound to identity + scope + expiry",      1, False, BLACK),
        ("Verifiable locally – no NRF round-trip", 1, False, BLACK),
        ("Why not HMAC?",                           0, True,  RED),
        ("Symmetric – requires shared secret",     1, False, BLACK),
        ("Hard to distribute across many AMFs",    1, False, BLACK),
    ],
    right_items=[
        ("Why ECDSA P-256:",                       0, True,  BLUE),
        ("Asymmetric – public key only at AMF",    1, False, BLACK),
        ("P-256 signature: 64 bytes",              1, False, BLACK),
        ("Public key: 33 bytes (compressed)",      1, False, BLACK),
        ("micro-ecc library: ~1500 lines of C",    1, False, BLACK),
        ("No OpenSSL dependency",                  1, False, BLACK),
        ("NIST standard, widely deployed",         1, False, BLACK),
        ("3GPP already uses ECC in 5G-AKA",        1, False, BLACK),
    ],
)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 18 – TOKEN FORMAT
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Scope Token Format", n)
add_bullets(s, [
    ("Pipe-delimited ASCII string appended to the OCI header as  ; Scope-Token: <value>", 0, True, BLUE),
    ("<nf_uuid> | <sst> | <sd_hex6> | <dnn> | <expiry_unix> | <sig_128hex>", 0, False, RGBColor(0,100,0)),
    ("Example:", 0, False, BLACK),
    ("a1b2c3d4-1234-5678-abcd-ef0123456789|1|000001|internet|1748000000|3f2a...(128 hex)",
     1, False, RGBColor(0,100,0)),
    ("Field design:", 0, True, BLUE),
    ("NF UUID: binds token to one NF identity – prevents replay by different NF",         1, False, BLACK),
    ("SST + SD (6-digit hex): explicit slice scope – prevents escalation to other slice", 1, False, BLACK),
    ("DNN: scopes to one data network per slice",                                          1, False, BLACK),
    ("Expiry (Unix timestamp): simple integer compare – no date parsing",                  1, False, BLACK),
    ("128-hex signature (64 bytes): safe in HTTP headers – no quoting needed",             1, False, BLACK),
    ("Signature covers: SHA-256(uuid|sst|sd|dnn|expiry)",                                  0, True,  BLUE),
], base_size=20)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 19 – NRF: OPERATOR POLICY
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "NRF: Operator Policy (nssf_policy)", n)
two_col(s,
    left_items=[
        ("Configured in nrf.yaml by the operator", 0, True, BLUE),
        ("Maps SMF IP → authorized (sst, sd, dnn)",1, False, BLACK),
        ("NRF checks this policy at registration",  1, False, BLACK),
        ("NOT the self-reported NF profile",        1, True,  RED),
        ("nrf.yaml example:", 0, True, BLUE),
        ("nssf_policy:",                             1, False, RGBColor(0,100,0)),
        ("  - smf_addr: 127.0.0.4",                 1, False, RGBColor(0,100,0)),
        ("    sst: 1   sd: 000001   dnn: internet",  1, False, RGBColor(0,100,0)),
        ("  - smf_addr: 127.0.0.24",                 1, False, RGBColor(0,100,0)),
        ("    sst: 1   sd: 000002   dnn: internet",  1, False, RGBColor(0,100,0)),
    ],
    right_items=[
        ("Why this works:",                          0, True,  BLUE),
        ("Operator configures policy before deploy", 1, False, BLACK),
        ("SMF cannot change it – it's on the NRF",  1, False, BLACK),
        ("SMF-B at 127.0.0.24 → only sd=000002",    1, True,  RGBColor(0,120,0)),
        ("No entry for 127.0.0.24 + sd=000001",      1, False, BLACK),
        ("NRF denies token for sd=000001 to SMF-B",  1, True,  RED),
        ("Profile poisoning irrelevant – policy is separate",
                                                      1, False, BLACK),
    ],
)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 20 – TOKEN ISSUANCE SCREENSHOT
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "NRF Issues Scope Token to SMF-A", n)
place_img(s, "token_ask", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 21 – AMF 9-STEP VERIFICATION
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "AMF: 9-Step Token Verification", n)
two_col(s,
    left_items=[
        ("Steps 1–5 (fast checks):", 0, True, BLUE),
        ("1. NULL check – token present?",         1, False, BLACK),
        ("2. Parse – 6 pipe-separated fields?",    1, False, BLACK),
        ("3. Expiry – time(NULL) < expiry?",        1, False, BLACK),
        ("4. Sig length – exactly 128 hex chars?", 1, False, BLACK),
        ("5. Hex decode – valid hex string?",       1, False, BLACK),
        ("Any failure → drop OCI silently",         0, True,  RED),
    ],
    right_items=[
        ("Steps 6–9 (crypto + binding):", 0, True, BLUE),
        ("6. Hash – SHA-256(uuid|sst|sd|dnn|expiry)", 1, False, BLACK),
        ("7. ECDSA verify – uECC_verify(pubkey, hash, sig)",
                                                      1, True, BLUE),
        ("8. Identity bind – token UUID == OCI NF-Instance?", 1, False, BLACK),
        ("9. Scope check – token (sst,sd) == OCI S-NSSAI?",   1, False, BLACK),
        ("All pass → store OCI (legitimate overload)",          0, True, RGBColor(0,120,0)),
        ("Step 8 blocks replay;  Step 9 blocks escalation",    0, False, BLACK),
    ],
)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 22 – FORGED TOKEN BLOCKED
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "ECDSA Defense – Forged Token Blocked", n)
place_img(s, "s41", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 23 – VALID TOKEN ACCEPTED
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "ECDSA Defense – Valid Token Accepted (Legitimate OCI)", n)
place_img(s, "s42", Inches(0.5), Inches(1.2), Inches(12.0), Inches(5.5))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 24 – OPEN5GS BUG
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Bug Found: Open5GS OCI Throttle Never Expired", n)
add_bullets(s, [
    ("Discovered during latency experiments – throttle state persisted after ovalidity window", 0, True, RED),
    ("lib/sbi/message.h  –  original struct had NO expiry field:",                             0, False, BLACK),
    ("typedef struct amf_overload_info_s { int reduction_metric; } amf_overload_info_t;",       1, False, RGBColor(0,100,0)),
    ("ovalidity is parsed from the header but the value was never stored anywhere",             0, True,  RED),
    ("Once set, the throttle stayed forever – violating TS 29.500 §5.2.3.2.9",                 0, True,  RED),
    ("Fix:", 0, True, BLUE),
    ("Added  time_t valid_until  to the struct",                                                 1, False, BLACK),
    ("Set  valid_until = time(NULL) + validity_seconds  when storing OCI",                      1, False, BLACK),
    ("Added eviction check in PDU session path before consulting throttle table",               1, False, BLACK),
    ("After fix: throttle auto-expires → cycles work → clean latency samples collected",        0, True, RGBColor(0,120,0)),
], base_size=20)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 25 – EVALUATION SETUP
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Evaluation Setup", n)
two_col(s,
    left_items=[
        ("Tools & Versions:", 0, True, BLUE),
        ("Open5GS v2.7.6  –  5G core",              1, False, BLACK),
        ("UERANSIM v3.2.7  –  UE + gNB simulator",  1, False, BLACK),
        ("Ubuntu Linux, loopback NF communication",  1, False, BLACK),
        ("micro-ecc P-256 (secp256r1)",              1, False, BLACK),
        ("clock_gettime(CLOCK_MONOTONIC) for timing",1, False, BLACK),
        ("What we measured:", 0, True, BLUE),
        ("Time inside amf_verify_scope_token() only",1, False, BLACK),
        ("Three paths: no-token / valid / forged",   1, False, BLACK),
    ],
    right_items=[
        ("Sample counts:", 0, True, BLUE),
        ("No-token path:     108 samples",  1, True,  BLUE),
        ("Valid-token path:   47 samples",  1, True,  RGBColor(0,120,0)),
        ("Forged-token path: 131 samples",  1, True,  RED),
        ("Total:             286 samples",  1, False, BLACK),
        ("Note:", 0, True, BLUE),
        ("First 45 valid-token samples discarded",   1, False, BLACK),
        ("CPU frequency scaling caused bimodal gap", 1, False, BLACK),
        ("Re-collected after CPU at stable frequency",1, False, BLACK),
    ],
)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 26 – LATENCY FIGURE
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Evaluation: Latency & Bytes Overhead", n)
place_img(s, "fig1", Inches(0.3), Inches(1.15), Inches(12.7), Inches(5.8))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 27 – CDF + TIMELINE
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Evaluation: CDF + Attack Impact Timeline", n)
place_img(s, "fig2", Inches(0.3), Inches(1.15), Inches(12.7), Inches(5.8))

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 28 – LATENCY NUMBERS
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Evaluation: Key Numbers", n)
two_col(s,
    left_items=[
        ("Latency results:", 0, True, BLUE),
        ("No-token path:    313 ns mean",             1, False, BLACK),
        ("Valid-token path: 1595 µs mean",            1, False, BLACK),
        ("Forged-token path: 1618 µs mean",           1, False, BLACK),
        ("ECDSA overhead:  ~1.6 ms",                  1, True,  BLUE),
        ("P95 (valid):  1755 µs",                     1, False, BLACK),
        ("Timing difference (valid vs forged): 23 µs",0, True,  RGBColor(0,120,0)),
        ("StdDev > difference → no side-channel",     0, True,  RGBColor(0,120,0)),
    ],
    right_items=[
        ("Bytes overhead:", 0, True, BLUE),
        ("Without Scope-Token:  201 bytes",           1, False, BLACK),
        ("With Scope-Token:     410 bytes",           1, False, BLACK),
        ("+209 bytes  (2.04×)",                        1, True,  BLUE),
        ("Is 1.6 ms acceptable?", 0, True, BLUE),
        ("OCI events happen only during real overload",1, False, BLACK),
        ("Not on every PDU session request",           1, False, BLACK),
        ("PDU setup takes 100s of ms end-to-end",      1, False, BLACK),
        ("1.6 ms on one message is not the bottleneck",1, True,  RGBColor(0,120,0)),
    ],
)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 29 – SECURITY PROPERTIES
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Security Properties Verified", n)
add_bullets(s, [
    ("Forged token blocked:  all-zero sig fails ECDSA step 7",                   0, True,  RGBColor(0,120,0)),
    ("Slice A sessions continue normally when SMF-B attacks",                     0, True,  RGBColor(0,120,0)),
    ("Profile poisoning defeated: NRF policy denies token to SMF-B for sd=000001", 0, True, RGBColor(0,120,0)),
    ("Token replay blocked  (step 8 – identity binding):",                        0, False, BLACK),
    ("SMF-A's valid token cannot be used by SMF-B – UUIDs differ",               1, False, BLACK),
    ("Scope escalation blocked  (step 9 – scope check):",                         0, False, BLACK),
    ("A token for sd=000002 cannot claim overload for sd=000001",                 1, False, BLACK),
    ("No timing side-channel:  23 µs difference << 107–146 µs std deviation",    0, True,  RGBColor(0,120,0)),
    ("Expiry enforced:  throttle auto-evicts after ovalidity window (bug fix)",   0, True,  RGBColor(0,120,0)),
], base_size=21)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 30 – FILES CHANGED
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Implementation Summary – Files Modified", n)
add_bullets(s, [
    ("src/nrf/nnrf-handler.c",    0, True,  BLUE),
    ("Key generation (uECC_make_key), nssf_policy check, nrf_generate_scope_token()", 1, False, BLACK),
    ("src/nrf/context.h / context.c", 0, True, BLUE),
    ("nrf_nssf_policy_t struct, YAML parser for nssf_policy block",                  1, False, BLACK),
    ("src/amf/sbi-path.c",        0, True,  BLUE),
    ("Oracle check, amf_ensure_pubkey(), amf_verify_scope_token() (9 steps), expiry eviction, timing", 1, False, BLACK),
    ("lib/sbi/message.h",         0, True,  BLUE),
    ("Added time_t valid_until to amf_overload_info_t  (bug fix)",                   1, False, BLACK),
    ("src/smf/sbi-path.c",        0, True,  BLUE),
    ("SMF-A: store + forward scope token;  SMF-B: forged token; buffer 1024→1536",   1, False, BLACK),
    ("install/etc/open5gs/nrf.yaml", 0, True, BLUE),
    ("Added nssf_policy section with two policy entries",                             1, False, BLACK),
], base_size=19)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 31 – CONCLUSION
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Conclusion", n)
add_bullets(s, [
    ("Demonstrated a protocol-level DoS: rogue NF sends forged OCI → AMF blocks entire slice", 0, True, BLUE),
    ("Attack needs no exploit, no MITM, no privilege escalation – just a registered NF",        0, False, BLACK),
    ("Oracle defense (WO 2023/038756 A1) implemented and bypassed via NRF profile poisoning",   0, False, BLACK),
    ("Root cause: NRF accepts self-reported profiles – self-report ≠ operator authorization",    0, True,  RED),
    ("ECDSA scope-token defense:", 0, True, BLUE),
    ("NRF signs capability token at registration based on operator nssf_policy",                  1, False, BLACK),
    ("AMF verifies 9-step chain: format → expiry → ECDSA → identity → scope",                   1, False, BLACK),
    ("Defeats naive attack, profile poisoning, replay, and scope escalation",                     1, True,  RGBColor(0,120,0)),
    ("Bonus: found + fixed Open5GS bug – OCI throttle state never expired",                       0, True,  BLUE),
    ("Overhead: ~1.6 ms ECDSA verify per OCI event  |  +209 bytes per OCI message",              0, False, BLACK),
    ("No exploitable timing side-channel: 23 µs diff < measurement noise",                        0, False, BLACK),
], base_size=20)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 32 – FUTURE WORK
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "Future Work", n)
add_bullets(s, [
    ("Token refresh: SMF should renew token before 24-hour expiry without full re-registration", 0, False, BLACK),
    ("Standardization: propose Scope-Token as a 3GPP TS 29.500 extension",                       0, False, BLACK),
    ("Multi-NRF federation: public key distribution across multiple NRF instances",              0, False, BLACK),
    ("Distributed testbed: measure latency with real network delays between NF VMs",              0, False, BLACK),
    ("Audit other SBI response headers for similar sender-authorization gaps",                    0, False, BLACK),
    ("Dynamic policy updates: integrate nssf_policy with OSS/BSS provisioning system",           0, False, BLACK),
    ("Behavioral anomaly detection: flag instantaneous 0→100% ORM jumps as suspicious",          0, False, BLACK),
], base_size=22)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 33 – REFERENCES
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = new_slide(prs, "References", n)
refs = [
    "[1] 3GPP TS 29.500, Technical Realization of Service Based Architecture, 2023.",
    "[2] 3GPP TS 23.501, System Architecture for the 5G System, 2023.",
    "[3] Loehr et al., Methods and Apparatus for Overload Control in SBA, WO 2023/038756 A1.",
    "[4] P. Tiwari, A. A. Franklin, Securing Shared NFs in 5G: Preventing Unauthorized Slice Access, IEEE WoWMoM 2025.",
    "[5] S. Holtmanns et al., 5G SBA: Threats and Countermeasures for the NRF, IEEE Commun. Mag., 2021.",
    "[6] C. De Alwis et al., A Survey on Network Slicing Security, IEEE Commun. Surveys & Tutorials, 2024.",
    "[7] R. Bassil et al., Signaling Oriented Denial of Service on LTE Networks, ACM SIGCOMM CCR, 2013.",
    "[8] K. Ledger, micro-ecc: ECDH and ECDSA for 8/32/64-bit processors, github.com/kmackay/micro-ecc.",
    "[9] Open5GS Contributors, Open5GS: Open Source 5G Core Network, open5gs.org, 2024.",
    "[10] A. Gürcan, UERANSIM: Open Source 5G UE and RAN Simulator, github.com/aligungr/UERANSIM, 2024.",
]
txb_s = s.shapes.add_textbox(CX, CY, CW, CH)
tf = txb_s.text_frame; tf.word_wrap = True
first = True
for ref in refs:
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    first = False
    p.space_before = Pt(5)
    r = p.add_run(); r.text = ref
    r.font.size = Pt(17); r.font.name = FONT
    r.font.color.rgb = BLACK

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 34 – THANK YOU
# ═════════════════════════════════════════════════════════════════════════════
n += 1
s = prs.slides.add_slide(prs.slide_layouts[6])
_rect(s, 0, 0, SW, Inches(1.5), BLUE)
_rect(s, 0, SH - Inches(2.2), SW, Inches(2.2), BLUE)
_txt(s, "THANK YOU !",
     Inches(1), SH - Inches(1.9), SW - Inches(2), Inches(1.7),
     size=72, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
_txt(s, "Questions?",
     Inches(3), Inches(1.7), Inches(7), Inches(1.2),
     size=40, color=BLUE, align=PP_ALIGN.CENTER)
_txt(s, "Akanksha Dadhich  |  23M0830  |  ISRDC Lab, IIT Bombay",
     Inches(2), Inches(3.0), Inches(9), Inches(0.5),
     size=22, color=BLACK, align=PP_ALIGN.CENTER)
_txt(s, "ISRDC, CSE,  IIT BOMBAY",
     Inches(0.2), SH - Inches(0.43), Inches(5), Inches(0.38),
     size=14, bold=True, color=WHITE)
_txt(s, str(n), SW - Inches(0.8), SH - Inches(0.43),
     Inches(0.6), Inches(0.38), size=14, color=WHITE, align=PP_ALIGN.RIGHT)

# ── save ──────────────────────────────────────────────────────────────────────
OUT = "/home/akansha/open5gs/MTP2_Presentation_Akanksha.pptx"
prs.save(OUT)
print(f"Saved → {OUT}  ({len(prs.slides)} slides)")
