#!/usr/bin/env python3
"""
Generate all publication-quality figures for the OCI paper and thesis PPT.
Run:  python3 generate_figures.py
Output files go to  ~/open5gs/paper/  and  ~/open5gs/
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.gridspec as gridspec
import numpy as np
import os

OUT  = "/home/akansha/open5gs/paper"
OUT2 = "/home/akansha/open5gs"       # duplicate to root for PPT script

DPI  = 180

# ── colour palette ────────────────────────────────────────────────────────────
C_BLUE   = "#1A477B"
C_RED    = "#C0392B"
C_GREEN  = "#1E8449"
C_ORANGE = "#D35400"
C_GREY   = "#7F8C8D"
C_LBLUE  = "#2980B9"
C_LGREEN = "#27AE60"
C_LGREY  = "#BDC3C7"
C_YELLOW = "#F39C12"
C_BG     = "#F8F9FA"

plt.rcParams.update({
    "font.family":     "DejaVu Sans",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "figure.facecolor":   "white",
    "axes.facecolor":     "white",
})

def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    path2 = os.path.join(OUT2, name)
    fig.savefig(path2, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved → {name}")


# ══════════════════════════════════════════════════════════════════════════════
# 1.  CPU OVERHEAD BAR CHART
# ══════════════════════════════════════════════════════════════════════════════
def fig_cpu():
    labels = ["Idle\n(no attack)", "Attack\n(no defense)", "Attack\n(ECDSA defense)"]
    values = [0.00, 0.13, 0.23]
    colors = [C_GREY, C_RED, C_BLUE]

    fig, ax = plt.subplots(figsize=(5, 3.4))
    bars = ax.bar(labels, values, color=colors, width=0.48, zorder=3,
                  edgecolor="white", linewidth=1.2)

    # value labels on top of bars
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, v + 0.005,
                f"{v:.2f}%", ha="center", va="bottom", fontsize=10, fontweight="bold")

    # delta annotation
    ax.annotate("", xy=(2, 0.23), xytext=(1, 0.13),
                arrowprops=dict(arrowstyle="<->", color=C_ORANGE, lw=1.8))
    ax.text(1.5, 0.195, "+0.10%\nECDSA\noverhead",
            ha="center", va="bottom", fontsize=8, color=C_ORANGE, fontweight="bold")

    ax.set_ylabel("AMF CPU Utilization (%)", fontsize=10)
    ax.set_ylim(0, 0.35)
    ax.set_yticks([0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30])
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_title("AMF CPU Overhead: Idle vs. Attack vs. ECDSA Defense\n"
                 "(pidstat, 30 s window, 24-core host)", fontsize=9, pad=8)
    fig.tight_layout()
    save(fig, "fig_cpu_overhead.png")


# ══════════════════════════════════════════════════════════════════════════════
# 2.  TESTBED TOPOLOGY DIAGRAM
# ══════════════════════════════════════════════════════════════════════════════
def _box(ax, x, y, w, h, label, sublabel="", color=C_BLUE, textcolor="white", fontsize=9):
    rect = FancyBboxPatch((x - w/2, y - h/2), w, h,
                          boxstyle="round,pad=0.04", linewidth=1.5,
                          edgecolor=color, facecolor=color, zorder=3)
    ax.add_patch(rect)
    ax.text(x, y + (0.04 if sublabel else 0), label,
            ha="center", va="center", fontsize=fontsize,
            fontweight="bold", color=textcolor, zorder=4)
    if sublabel:
        ax.text(x, y - 0.12, sublabel, ha="center", va="center",
                fontsize=6.5, color=textcolor, alpha=0.85, zorder=4)

def _arrow(ax, x0, y0, x1, y1, color=C_GREY, label="", style="-|>"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle=style, color=color, lw=1.4,
                                connectionstyle="arc3,rad=0.0"))
    if label:
        mx, my = (x0+x1)/2, (y0+y1)/2
        ax.text(mx, my + 0.04, label, ha="center", va="bottom",
                fontsize=6.5, color=color)

def fig_testbed():
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)

    # ── UE + gNB (left) ────────────────────────────────────────────────────
    _box(ax, 1.0, 3.8, 1.1, 0.55, "UE", "UERANSIM", color="#5D6D7E")
    _box(ax, 1.0, 2.6, 1.1, 0.55, "gNB", "UERANSIM", color="#5D6D7E")
    _arrow(ax, 1.0, 3.52, 1.0, 2.88)        # UE→gNB

    # ── Core (centre) ──────────────────────────────────────────────────────
    _box(ax, 3.5, 3.8, 1.15, 0.55, "AMF",  "Access & Mobility", color=C_BLUE)
    _box(ax, 5.8, 4.5, 1.15, 0.55, "NRF",  "NF Repository",     color=C_BLUE)
    _box(ax, 5.8, 3.8, 1.15, 0.55, "SMF-A","Slice 1 (victim)",  color=C_LGREEN)
    _box(ax, 5.8, 2.9, 1.15, 0.55, "SMF-B","Slice 2 (rogue)",   color=C_RED)
    _box(ax, 8.3, 3.8, 1.15, 0.55, "UPF",  "User Plane",        color=C_BLUE)
    _box(ax, 3.5, 2.6, 1.15, 0.55, "AUSF", "Auth Server",       color="#7D3C98")
    _box(ax, 3.5, 1.5, 1.15, 0.55, "UDM",  "Data Mgmt",         color="#7D3C98")

    # ── Links ──────────────────────────────────────────────────────────────
    _arrow(ax, 1.55, 2.65, 2.92, 3.65, label="N1/N2")          # gNB→AMF
    _arrow(ax, 4.07, 3.80, 5.22, 3.80, label="N11")             # AMF→SMF-A
    _arrow(ax, 4.07, 3.65, 5.22, 3.00, color=C_RED, label="N11 OCI attack") # AMF←SMF-B
    _arrow(ax, 6.37, 3.80, 7.72, 3.80, label="N4")              # SMF-A→UPF
    _arrow(ax, 3.50, 3.52, 3.50, 2.88)                          # AMF↓AUSF
    _arrow(ax, 3.50, 2.32, 3.50, 1.77)                          # AUSF↓UDM

    # NRF discovery arrows (dashed style via annotation trick)
    ax.annotate("", xy=(5.22, 4.50), xytext=(4.07, 4.0),
                arrowprops=dict(arrowstyle="-|>", color=C_LBLUE, lw=1.2,
                                linestyle="dashed"))
    ax.text(4.5, 4.3, "NF Discovery", fontsize=6.5, color=C_LBLUE, rotation=15)

    ax.annotate("", xy=(5.22, 4.30), xytext=(5.80, 4.22),
                arrowprops=dict(arrowstyle="-|>", color=C_LBLUE, lw=1.2,
                                linestyle="dashed"))

    # ── Legend ─────────────────────────────────────────────────────────────
    handles = [
        mpatches.Patch(color=C_LGREEN, label="Legitimate SMF (SMF-A, slice 1)"),
        mpatches.Patch(color=C_RED,    label="Rogue SMF (SMF-B, slice 2) — attacker"),
        mpatches.Patch(color=C_BLUE,   label="Open5GS core NF"),
        mpatches.Patch(color="#5D6D7E",label="UERANSIM (UE + gNB)"),
    ]
    ax.legend(handles=handles, loc="lower center", ncol=2,
              fontsize=7.5, framealpha=0.9, bbox_to_anchor=(0.5, -0.02))

    ax.set_title("Testbed Topology — Open5GS + UERANSIM (single VM, loopback SBA)",
                 fontsize=9, pad=6)
    fig.tight_layout()
    save(fig, "fig_testbed.png")


# ══════════════════════════════════════════════════════════════════════════════
# 3.  ATTACK SEQUENCE DIAGRAM
# ══════════════════════════════════════════════════════════════════════════════
def _seq_actor(ax, x, y_top, y_bot, label, color=C_BLUE):
    """Draw vertical lifeline + actor box."""
    ax.plot([x, x], [y_top - 0.35, y_bot], color=color, lw=1, linestyle="--", zorder=1)
    rect = FancyBboxPatch((x - 0.55, y_top - 0.3), 1.10, 0.55,
                          boxstyle="round,pad=0.04",
                          edgecolor=color, facecolor=color, linewidth=1.3, zorder=3)
    ax.add_patch(rect)
    ax.text(x, y_top - 0.02, label, ha="center", va="center",
            fontsize=8, fontweight="bold", color="white", zorder=4)

def _seq_arrow(ax, x0, x1, y, label, color="black", style="->", fontsize=7.5,
               label_side="top", dashed=False):
    ls = "dashed" if dashed else "solid"
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle=style, color=color, lw=1.3,
                                linestyle=ls))
    mx = (x0 + x1) / 2
    dy = 0.09 if label_side == "top" else -0.15
    ax.text(mx, y + dy, label, ha="center", va="bottom" if dy > 0 else "top",
            fontsize=fontsize, color=color)

def fig_attack_sequence():
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    ax.set_xlim(0, 9); ax.set_ylim(0, 7.5)
    ax.axis("off")

    # Actors  x positions
    XUE, XgNB, XAMF, XSMFA, XSMFB, XNRF = 0.8, 2.2, 3.8, 5.5, 7.0, 8.5
    YTOP = 7.2

    _seq_actor(ax, XUE,  YTOP, 0.3, "UE",    color="#5D6D7E")
    _seq_actor(ax, XgNB, YTOP, 0.3, "gNB",   color="#5D6D7E")
    _seq_actor(ax, XAMF, YTOP, 0.3, "AMF",   color=C_BLUE)
    _seq_actor(ax, XSMFA,YTOP, 0.3, "SMF-A", color=C_LGREEN)
    _seq_actor(ax, XSMFB,YTOP, 0.3, "SMF-B", color=C_RED)
    _seq_actor(ax, XNRF, YTOP, 0.3, "NRF",   color=C_BLUE)

    # ── Normal UE flow (grey) ───────────────────────────────────────────────
    y = 6.6
    ax.text(0.05, y + 0.12, "①", fontsize=9, color=C_GREY, fontweight="bold")
    _seq_arrow(ax, XUE, XgNB, y, "Registration Request", color=C_GREY)

    y = 6.1
    _seq_arrow(ax, XgNB, XAMF, y, "Initial UE Message", color=C_GREY)

    y = 5.6
    _seq_arrow(ax, XAMF, XNRF, y, "NF Discovery (SMF)", color=C_GREY, dashed=True)
    _seq_arrow(ax, XNRF, XAMF, y - 0.28, "SMF-A profile", color=C_GREY, dashed=True,
               label_side="bot")

    y = 5.0
    _seq_arrow(ax, XAMF, XSMFA, y, "PDU Session Create (slice 1)", color=C_LGREEN)
    _seq_arrow(ax, XSMFA, XAMF, y - 0.28, "200 OK + OCI (SMF-A, slice 1)",
               color=C_LGREEN, label_side="bot")

    y = 4.4
    _seq_arrow(ax, XAMF, XUE, y, "PDU Session Accept  ✓  UE connected",
               color=C_LGREEN, style="->")

    # ── Attack phase (red) ─────────────────────────────────────────────────
    ax.axhline(y=4.0, xmin=0.05, xmax=0.95, color=C_RED, linewidth=0.8,
               linestyle=":", alpha=0.6)
    ax.text(4.5, 4.12, "⚠  Attack begins: SMF-B sends forged OCI",
            ha="center", fontsize=8, color=C_RED, style="italic")

    y = 3.6
    ax.text(0.05, y + 0.12, "②", fontsize=9, color=C_RED, fontweight="bold")
    _seq_arrow(ax, XSMFB, XAMF, y,
               "HTTP 200 + 3gpp-Sbi-Oci: max-rr=0, s-nssai={sst:1,sd:000001}",
               color=C_RED, fontsize=7)

    y = 3.1
    ax.text(XAMF - 0.2, y, "AMF stores OCI:\nmax-rr=0 for slice 1",
            ha="center", fontsize=7, color=C_RED,
            bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec=C_RED))

    y = 2.5
    ax.text(0.05, y + 0.12, "③", fontsize=9, color=C_RED, fontweight="bold")
    _seq_arrow(ax, XUE, XgNB, y, "New UE Registration Request", color=C_GREY)

    y = 2.0
    _seq_arrow(ax, XgNB, XAMF, y, "Initial UE Message", color=C_GREY)

    y = 1.5
    _seq_arrow(ax, XAMF, XSMFA, y, "PDU Session Create (slice 1)", color=C_RED,
               style="-[")
    ax.text((XAMF+XSMFA)/2, y - 0.22,
            "REJECTED — AMF enforces max-rr=0",
            ha="center", fontsize=7, color=C_RED, style="italic")

    y = 0.9
    _seq_arrow(ax, XAMF, XUE, y,
               "5GSM Cause #92: INSUFFICIENT_USER_PLANE_RESOURCES  ✗",
               color=C_RED)

    ax.set_title("OCI Poisoning Attack — Sequence Diagram\n"
                 "(SMF-B forges OCI for victim slice 1; all UEs rejected)",
                 fontsize=9.5, pad=6)
    fig.tight_layout()
    save(fig, "fig_attack_sequence.png")


# ══════════════════════════════════════════════════════════════════════════════
# 4.  DEFENSE / TOKEN FLOW SEQUENCE DIAGRAM
# ══════════════════════════════════════════════════════════════════════════════
def fig_defense_sequence():
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    ax.set_xlim(0, 9); ax.set_ylim(0, 7.5)
    ax.axis("off")

    XSMFB, XNRF, XAMF, XSMFA, XUE = 0.9, 2.6, 4.5, 6.4, 8.2
    YTOP = 7.2

    _seq_actor(ax, XSMFB, YTOP, 0.3, "SMF-B\n(attacker)", color=C_RED)
    _seq_actor(ax, XNRF,  YTOP, 0.3, "NRF",               color=C_BLUE)
    _seq_actor(ax, XAMF,  YTOP, 0.3, "AMF",               color=C_BLUE)
    _seq_actor(ax, XSMFA, YTOP, 0.3, "SMF-A",             color=C_LGREEN)
    _seq_actor(ax, XUE,   YTOP, 0.3, "UE",                color="#5D6D7E")

    # ── Token issuance (green, left side) ─────────────────────────────────
    y = 6.5
    ax.text(0.05, y + 0.12, "①", fontsize=9, color=C_LGREEN, fontweight="bold")
    ax.text(1.7, y + 0.2, "Token Request (nssf_policy check)", fontsize=7.5,
            color=C_LGREEN)
    _seq_arrow(ax, XSMFA, XNRF, y, "GET /nf-instances (SMF-A profile)", color=C_LGREEN)

    y = 5.95
    _seq_arrow(ax, XNRF, XSMFA, y, "200 OK + Scope-Token (sst=1,sd=000001,dnn=internet)",
               color=C_LGREEN, label_side="bot")

    y = 5.5
    ax.text(1.7, y + 0.2, "SMF-A attaches token to OCI", fontsize=7.5, color=C_LGREEN)
    _seq_arrow(ax, XSMFA, XAMF, y,
               "HTTP 200 + OCI + Scope-Token (sd=000001)", color=C_LGREEN)

    # ── Attacker tries same flow (red) ────────────────────────────────────
    ax.axhline(y=5.05, xmin=0.05, xmax=0.95, color=C_RED, lw=0.8,
               linestyle=":", alpha=0.6)
    ax.text(4.5, 5.17, "⚠  SMF-B attempts to forge OCI for slice 1",
            ha="center", fontsize=8, color=C_RED, style="italic")

    y = 4.7
    ax.text(0.05, y + 0.12, "②", fontsize=9, color=C_RED, fontweight="bold")
    _seq_arrow(ax, XSMFB, XNRF, y, "Request token for sst=1, sd=000001",
               color=C_RED)

    y = 4.2
    _seq_arrow(ax, XNRF, XSMFB, y,
               "403 Forbidden — SMF-B not in policy for slice 1",
               color=C_RED, label_side="bot")

    # Box: attacker uses own token (sd=000002) with forged S-NSSAI
    ax.text(1.75, 3.82,
            "SMF-B uses own token\n(sd=000002) with forged\nOCI claiming sd=000001",
            ha="center", fontsize=7, color=C_RED,
            bbox=dict(boxstyle="round,pad=0.35", fc="#FDEDEC", ec=C_RED))

    y = 3.4
    ax.text(0.05, y + 0.12, "③", fontsize=9, color=C_RED, fontweight="bold")
    _seq_arrow(ax, XSMFB, XAMF, y,
               "HTTP 200 + OCI (sd=000001) + Token (sd=000002)",
               color=C_RED)

    # ── AMF 9-step verification box ───────────────────────────────────────
    verify_box = FancyBboxPatch((3.55, 2.25), 1.90, 0.90,
                                boxstyle="round,pad=0.08",
                                edgecolor=C_BLUE, facecolor="#EBF5FB", lw=1.5, zorder=3)
    ax.add_patch(verify_box)
    ax.text(4.5, 3.15, "AMF 9-Step Verify", ha="center", fontsize=8,
            fontweight="bold", color=C_BLUE, zorder=4)
    steps = ["1-3: Parse & format check",
             "4-5: NRF lookup + ECDSA sig verify",
             "6-8: expiry, DNN, s-nssai scope",
             "9: token.sd ≠ OCI.sd → REJECT"]
    for i, s in enumerate(steps):
        col = C_RED if i == 3 else "#2C3E50"
        ax.text(3.65, 3.00 - i * 0.18, s, fontsize=6.5, color=col, zorder=4)

    y = 2.1
    _seq_arrow(ax, XAMF, XSMFB, y,
               "OCI DROPPED — scope escalation detected  ✗",
               color=C_RED)

    # ── Normal UE still connects ───────────────────────────────────────────
    y = 1.5
    ax.text(0.05, y + 0.12, "④", fontsize=9, color=C_LGREEN, fontweight="bold")
    _seq_arrow(ax, XAMF, XUE, y,
               "UE connects normally — slice 1 unthrottled  ✓",
               color=C_LGREEN)

    ax.set_title("ECDSA Scope-Token Defense — Flow Diagram\n"
                 "(NRF signs token per policy; AMF verifies 9 steps)",
                 fontsize=9.5, pad=6)
    fig.tight_layout()
    save(fig, "fig_defense_sequence.png")


# ══════════════════════════════════════════════════════════════════════════════
# 5.  SCOPE-TOKEN FORMAT / ANATOMY DIAGRAM
# ══════════════════════════════════════════════════════════════════════════════
def fig_token_anatomy():
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3)
    ax.axis("off")

    fields = [
        ("UUID\n(NF instance)", 1.8,  C_BLUE,   "36 B"),
        ("|",                   0.2,  "#999",    ""),
        ("SST",                 0.5,  C_LGREEN,  "1 B"),
        ("|",                   0.2,  "#999",    ""),
        ("SD\n(hex)",           0.8,  C_LGREEN,  "6 B"),
        ("|",                   0.2,  "#999",    ""),
        ("DNN",                 0.9,  C_ORANGE,  "8 B"),
        ("|",                   0.2,  "#999",    ""),
        ("Expiry\n(Unix ts)",   1.3,  C_ORANGE,  "10 B"),
        ("|",                   0.2,  "#999",    ""),
        ("ECDSA sig\n(P-256)",  2.1,  C_RED,     "128 B"),
    ]

    x = 0.05
    for label, w, color, size in fields:
        if label == "|":
            ax.text(x + w/2, 1.5, "|", ha="center", va="center",
                    fontsize=14, color="#aaa")
            x += w
            continue
        rect = FancyBboxPatch((x, 1.0), w, 0.9,
                              boxstyle="round,pad=0.04",
                              edgecolor="white", facecolor=color, lw=0, zorder=2)
        ax.add_patch(rect)
        ax.text(x + w/2, 1.45, label, ha="center", va="center",
                fontsize=7.5, fontweight="bold", color="white", zorder=3)
        if size:
            ax.text(x + w/2, 0.82, size, ha="center", va="top",
                    fontsize=7, color=color, fontweight="bold")
        x += w

    ax.text(5, 2.25, "Scope-Token  (195 bytes total)",
            ha="center", fontsize=10, fontweight="bold", color="#2C3E50")
    ax.text(5, 0.45,
            "Full  3gpp-Sbi-Oci  header with Scope-Token: ~410 bytes   "
            "(vs. ~201 bytes without token)",
            ha="center", fontsize=8, color=C_GREY)

    # brace under signature
    ax.annotate("", xy=(7.95, 0.95), xytext=(9.95, 0.95),
                arrowprops=dict(arrowstyle="<->", color=C_RED, lw=1.3))
    ax.text(8.95, 0.72, "operator\nprivate key", ha="center", fontsize=6.5,
            color=C_RED)

    fig.tight_layout()
    save(fig, "fig_token_anatomy.png")


# ══════════════════════════════════════════════════════════════════════════════
# 6.  LATENCY COMPARISON  (regenerate cleaner version)
# ══════════════════════════════════════════════════════════════════════════════
def fig_latency():
    labels  = ["No Token\n(baseline)", "Valid Token\n(ECDSA pass)", "Forged Token\n(ECDSA reject)"]
    means   = [0.000313, 1.595, 1.618]       # ms
    stdevs  = [0.000050, 0.080, 0.085]
    colors  = [C_GREY, C_LGREEN, C_RED]
    n_samples = 286

    fig, axes = plt.subplots(1, 2, figsize=(8, 3.5))

    # ── left: log-scale bar chart ────────────────────────────────────────
    ax = axes[0]
    bars = ax.bar(labels, means, yerr=stdevs, color=colors, width=0.5,
                  capsize=5, error_kw=dict(elinewidth=1.2, ecolor="black"),
                  zorder=3, edgecolor="white")
    for bar, v in zip(bars, means):
        ax.text(bar.get_x() + bar.get_width()/2, v * 1.4,
                f"{v*1000:.0f} µs" if v < 0.01 else f"{v:.3f} ms",
                ha="center", fontsize=8, fontweight="bold")
    ax.set_yscale("log")
    ax.set_ylabel("Latency (ms, log scale)", fontsize=9)
    ax.set_title(f"OCI Verification Latency\n(n={n_samples} samples)", fontsize=9)
    ax.yaxis.grid(True, which="both", linestyle="--", alpha=0.4, zorder=0)
    ax.set_ylim(1e-4, 10)

    # timing-side-channel annotation
    diff_ms = (means[2] - means[1]) * 1000
    ax.annotate(f"Δ = {diff_ms:.0f} µs\n(no timing side-channel)",
                xy=(2, means[2]), xytext=(1.3, 5),
                arrowprops=dict(arrowstyle="->", color="#555", lw=1),
                fontsize=7.5, color="#555",
                bbox=dict(boxstyle="round,pad=0.3", fc="lightyellow", ec="#aaa"))

    # ── right: bytes overhead bar ────────────────────────────────────────
    ax2 = axes[1]
    b_labels = ["Without\nScope-Token", "With\nScope-Token"]
    b_vals   = [201, 410]
    b_colors = [C_GREY, C_BLUE]
    bars2 = ax2.bar(b_labels, b_vals, color=b_colors, width=0.45, zorder=3,
                    edgecolor="white")
    for bar, v in zip(bars2, b_vals):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 5, f"{v} B",
                 ha="center", fontsize=10, fontweight="bold")
    ax2.annotate("", xy=(1, 410), xytext=(0, 201),
                arrowprops=dict(arrowstyle="<->", color=C_ORANGE, lw=1.5))
    ax2.text(0.5, 320, "+209 B\n(Scope-Token)", ha="center", fontsize=8,
             color=C_ORANGE, fontweight="bold")
    ax2.set_ylabel("Header Size (bytes)", fontsize=9)
    ax2.set_title("3gpp-Sbi-Oci Header Size\n(bytes overhead)", fontsize=9)
    ax2.set_ylim(0, 500)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.4, zorder=0)

    fig.suptitle("Evaluation: Latency and Bytes Overhead of ECDSA Scope-Token",
                 fontsize=10, fontweight="bold", y=1.01)
    fig.tight_layout()
    save(fig, "fig1_latency_bytes.png")


# ══════════════════════════════════════════════════════════════════════════════
# 7.  UE CONNECTIVITY TIMELINE  (normal vs under attack)
# ══════════════════════════════════════════════════════════════════════════════
def fig_ue_timeline():
    fig, axes = plt.subplots(2, 1, figsize=(8, 4.2), sharex=True)

    # ── Normal ────────────────────────────────────────────────────────────
    ax = axes[0]
    ax.set_title("Normal UE Registration (no attack)", fontsize=9, loc="left")
    ax.barh(0, 91,   left=0,   height=0.4, color=C_BLUE,   label="Registration (91 ms)")
    ax.barh(0, 494,  left=91,  height=0.4, color=C_LGREEN, label="PDU Session (494 ms)")
    ax.text(45,  0.02, "Reg\n91ms",  ha="center", va="center", fontsize=7.5,
            color="white", fontweight="bold")
    ax.text(338, 0.02, "PDU Session\n494ms", ha="center", va="center", fontsize=7.5,
            color="white", fontweight="bold")
    ax.axvline(585, color=C_LGREEN, lw=1.5, linestyle="--")
    ax.text(590, 0.02, "✓ Connected\n585ms", fontsize=7.5, color=C_LGREEN,
            va="center")
    ax.set_yticks([]); ax.set_xlim(0, 750)
    ax.yaxis.set_visible(False)
    ax.legend(loc="upper right", fontsize=7.5)
    ax.set_facecolor("#F0FFF4")

    # ── Under attack ──────────────────────────────────────────────────────
    ax2 = axes[1]
    ax2.set_title("UE Under OCI Poisoning Attack", fontsize=9, loc="left")
    ax2.barh(0, 18,  left=0,  height=0.4, color=C_BLUE, label="Registration (18 ms)")
    ax2.barh(0, 217, left=18, height=0.4, color=C_RED,  label="To first rejection (217 ms)")
    ax2.text(9,   0.02, "Reg\n18ms", ha="center", va="center", fontsize=7.5,
             color="white", fontweight="bold")
    ax2.text(127, 0.02, "↳ Rejected after 217ms", ha="center", va="center",
             fontsize=7.5, color="white", fontweight="bold")
    ax2.axvline(235, color=C_RED, lw=1.5, linestyle="--")
    ax2.text(240, 0.02, "✗ REJECTED\n(cause #92)",
             fontsize=7.5, color=C_RED, va="center")
    ax2.set_yticks([]); ax2.set_xlim(0, 750)
    ax2.yaxis.set_visible(False)
    ax2.legend(loc="upper right", fontsize=7.5)
    ax2.set_facecolor("#FFF5F5")
    ax2.set_xlabel("Time from registration start (ms)", fontsize=9)

    fig.suptitle("UE Connectivity Timeline: Normal vs. Under Attack",
                 fontsize=10, fontweight="bold")
    fig.tight_layout()
    save(fig, "fig2_cdf_timeline.png")


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Generating figures...")
    fig_cpu()
    fig_testbed()
    fig_attack_sequence()
    fig_defense_sequence()
    fig_token_anatomy()
    fig_latency()
    fig_ue_timeline()
    print("\nDone. All figures saved to paper/ and open5gs/")
