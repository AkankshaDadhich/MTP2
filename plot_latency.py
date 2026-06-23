#!/usr/bin/env python3
"""
OCI Scope-Token Defense — Paper Figures
Figure 1 (3 panels): Latency comparison | Valid vs Forged box plots | Bytes overhead
Figure 2 (2 panels): CDF all 3 paths (log scale) | UE rejection timeline
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Data ──────────────────────────────────────────────────────────────────────
no_token = [
    237,279,196,391,283,224,211,278,533,237,290,254,255,366,312,
    215,244,268,231,249,272,246,234,216,259,325,398,252,534,391,
    404,354,520,405,388,316,312,250,326,361,605,379,797,244,1076,
    345,417,542,259,223,248,240,251,383,225,249,232,233,236,213,
    211,243,400,283,334,426,259,246,226,408,215,227,229,336,
    263,236,250,273,309,252,250,275,271,278,267,329,272,271,286,
    260,415,234,353,298,388,257,271,226,245,254,277,250,471,246,
    321,270,619,278
]  # ns, 108 samples

valid_token = [
    1479449,1351482,1745911,1696368,1662255,1338875,1727192,1500236,
    1688339,1743404,1684403,1685566,1756429,1691827,1687781,1674863,
    1397940,1399115,1462546,1409631,1325559,1372653,1361236,1380837,
    1352645,1690250,1699081,1752367,1751013,1675735,1623280,1678409,
    1754875,1562702,1624359,1639491,1698520,1684688,1585756,1700730,
    1670203,1649919,1710997,1701566,1410164,1397576,1725363
]  # ns, 47 samples

forged_token = [
    1444080,1400357,1356367,1422513,1422762,1376377,1478013,1413592,
    1446280,1414690,1393836,1472119,1378361,1434190,1394413,1409595,
    1403016,1421573,1396263,1348346,1401878,1411437,1466582,1569147,
    1406881,1421581,1601869,1505139,1376300,1352374,1407683,1622945,
    1699022,1703480,1716515,1710575,1655791,1657529,1597789,1762497,
    1664903,1737245,1393055,1771878,1780253,1767523,1773086,1744942,
    1653872,1756024,1759218,1583055,1725706,1732143,1659280,1689281,
    1745147,1650970,1729757,1701529,1651941,1639895,1693227,1629910,
    1626023,1609879,1645694,1682280,1635323,1621018,1663129,1692350,
    1648301,1724527,1760513,1599105,1670242,1607342,1728151,1642776,
    1694061,1604748,1626593,1695712,1698688,1574442,1636524,1652711,
    1695454,1641987,1645958,1650745,1699389,1411622,1737517,1658556,
    1673146,1642343,1674510,1618577,1692433,1640471,1645923,1725017,
    1659824,1652554,1586605,1717675,1632576,1656935,1763247,1670006,
    1708445,1634727,1703504,1716777,1664099,1727606,1739409,1758647,
    1787958,1706091,1653073,1725423,1749239,1732087,1669068,1666037,
    1677351,1714670,1734843
]  # ns, 131 samples

bytes_no_token   = 201
bytes_with_token = 410

# ── Stats ─────────────────────────────────────────────────────────────────────
def stats(d):
    a = np.array(d)
    return dict(n=len(a), mean=np.mean(a), median=np.median(a),
                std=np.std(a), p95=np.percentile(a,95),
                mn=np.min(a), mx=np.max(a))

snt = stats(no_token)
svt = stats(valid_token)
sft = stats(forged_token)

print(f"No-token:     n={snt['n']}  mean={snt['mean']:.0f} ns")
print(f"Valid token:  n={svt['n']}  mean={svt['mean']/1000:.0f} µs")
print(f"Forged token: n={sft['n']}  mean={sft['mean']/1000:.0f} µs")

BLUE   = '#1565C0'
ORANGE = '#E65100'
RED    = '#B71C1C'
GREEN  = '#2E7D32'

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Latency + Bytes (3 panels)
# ══════════════════════════════════════════════════════════════════════════════
fig1, axes = plt.subplots(1, 3, figsize=(16, 5))
fig1.suptitle("OCI Scope-Token Defense: Overhead Evaluation",
              fontsize=13, fontweight='bold')

# ── F1-A: 3-bar latency (log scale) ──────────────────────────────────────────
ax = axes[0]
labels = ['No Token\n(no defense)', 'Valid Token\n(ECDSA pass)', 'Forged Token\n(ECDSA fail)']
means  = [snt['mean'], svt['mean'], sft['mean']]
colors = [BLUE, ORANGE, RED]
bars = ax.bar(labels, means, color=colors, width=0.5,
              edgecolor='black', linewidth=0.8)
for bar, val in zip(bars, means):
    lbl = f"{val:.0f} ns" if val < 2000 else f"{val/1000:.0f} µs"
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() * 1.8, lbl,
            ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.set_yscale('log')
ax.set_ylim(100, 1e8)
ax.set_ylabel("Latency (ns, log scale)", fontsize=10)
ax.set_title("AMF Verify Latency — 3 Paths", fontsize=10)
ax.text(0.5, 0.97, f"~{svt['mean']/snt['mean']:.0f}× overhead vs no-token",
        transform=ax.transAxes, ha='center', va='top', fontsize=8.5,
        color='darkred',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', alpha=0.9))

# ── F1-B: Box plot valid vs forged ───────────────────────────────────────────
ax = axes[1]
vt_us = np.array(valid_token)  / 1000
ft_us = np.array(forged_token) / 1000
bp = ax.boxplot([vt_us, ft_us], vert=True, patch_artist=True, widths=0.45,
                medianprops=dict(color='black', lw=2.5),
                whiskerprops=dict(lw=1.5), capprops=dict(lw=1.5),
                flierprops=dict(marker='o', markersize=4, alpha=0.5))
bp['boxes'][0].set_facecolor(ORANGE); bp['boxes'][0].set_alpha(0.8)
bp['boxes'][1].set_facecolor(RED);    bp['boxes'][1].set_alpha(0.8)
ax.set_xticks([1, 2])
ax.set_xticklabels([f'Valid Token\n(n={svt["n"]})', f'Forged Token\n(n={sft["n"]})'], fontsize=9)
ax.set_ylabel("Verify Latency (µs)", fontsize=10)
ax.set_title("Valid vs Forged Distribution\n(no timing side-channel)", fontsize=10)
p1 = mpatches.Patch(color=ORANGE, label=f'Valid  mean={svt["mean"]/1000:.0f} µs')
p2 = mpatches.Patch(color=RED,    label=f'Forged mean={sft["mean"]/1000:.0f} µs')
ax.legend(handles=[p1, p2], fontsize=8, loc='lower right')

# ── F1-C: Bytes overhead ─────────────────────────────────────────────────────
ax = axes[2]
bars = ax.bar(['Without\nScope-Token', 'With\nScope-Token'],
              [bytes_no_token, bytes_with_token],
              color=[GREEN, ORANGE], width=0.45, edgecolor='black', linewidth=0.8)
for bar, val in zip(bars, [bytes_no_token, bytes_with_token]):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 6, f"{val} B",
            ha='center', va='bottom', fontsize=11, fontweight='bold')
ax.annotate(f"+{bytes_with_token - bytes_no_token} B\n({bytes_with_token/bytes_no_token:.1f}×)",
            xy=(1, bytes_with_token), xytext=(0.5, 350),
            ha='center', fontsize=9.5, color='darkred', fontweight='bold',
            arrowprops=dict(arrowstyle='->', color='darkred', lw=1.2))
ax.set_ylabel("3GPP-SBI-OCI Header Size (bytes)", fontsize=10)
ax.set_title("Per-Message Bytes Overhead", fontsize=10)
ax.set_ylim(0, 490)

fig1.tight_layout()
fig1.savefig("/home/akansha/open5gs/fig1_latency_bytes.pdf", bbox_inches='tight', dpi=150)
fig1.savefig("/home/akansha/open5gs/fig1_latency_bytes.png", bbox_inches='tight', dpi=150)
print("Saved: fig1_latency_bytes.pdf/png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — CDF all 3 paths + UE rejection timeline (2 panels)
# ══════════════════════════════════════════════════════════════════════════════
fig2, axes2 = plt.subplots(1, 2, figsize=(13, 5))
fig2.suptitle("OCI Scope-Token Defense: Security Properties",
              fontsize=13, fontweight='bold')

# ── F2-A: CDF all 3 paths (log scale X) ──────────────────────────────────────
ax = axes2[0]
paths = [
    (no_token,     BLUE,   f'No Token (n={snt["n"]})  mean={snt["mean"]:.0f} ns'),
    (valid_token,  ORANGE, f'Valid Token (n={svt["n"]})  mean={svt["mean"]/1000:.0f} µs'),
    (forged_token, RED,    f'Forged Token (n={sft["n"]})  mean={sft["mean"]/1000:.0f} µs'),
]
for data, color, label in paths:
    sorted_d = np.sort(np.array(data))
    cdf = np.arange(1, len(sorted_d)+1) / len(sorted_d) * 100
    ax.plot(sorted_d, cdf, color=color, lw=2.5, label=label)

ax.set_xscale('log')
ax.set_xlabel("Verify Latency (ns, log scale)", fontsize=11)
ax.set_ylabel("Cumulative % of samples", fontsize=11)
ax.set_title("CDF: All 3 Verify Paths\n(log scale — 5000× gap between no-token and ECDSA)", fontsize=10)
ax.legend(fontsize=8.5, loc='upper left')
ax.set_ylim(0, 105)
ax.grid(True, which='both', alpha=0.25)
ax.axvline(1000,    color='gray', ls=':', lw=1, alpha=0.5)   # 1 µs
ax.axvline(1000000, color='gray', ls=':', lw=1, alpha=0.5)   # 1 ms
ax.text(1100,    50, '1 µs', fontsize=7.5, color='gray', rotation=90, va='center')
ax.text(1100000, 50, '1 ms', fontsize=7.5, color='gray', rotation=90, va='center')

# ── F2-B: UE rejection timeline ──────────────────────────────────────────────
ax = axes2[1]
oci_windows  = np.arange(6)
ues_normal   = [5, 0, 0, 0, 0, 0]
ues_rejected = [0, 12, 12, 12, 12, 12]
w = 0.35
ax.bar(oci_windows - w/2, ues_normal,   width=w, label='UEs served',    color=GREEN, edgecolor='black', lw=0.7)
ax.bar(oci_windows + w/2, ues_rejected, width=w, label='UEs rejected',  color=RED,   edgecolor='black', lw=0.7, alpha=0.85)
ax.axvspan(-0.5, 0.5, alpha=0.07, color='green')
ax.axvspan(0.5,  5.5, alpha=0.07, color='red')
ax.annotate('Attack starts\n(poisoned OCI)', xy=(1, 12.5),
            xytext=(2.2, 14.5), fontsize=8.5, color='darkred', fontweight='bold',
            arrowprops=dict(arrowstyle='->', color='darkred'))
ax.set_xticks(oci_windows)
ax.set_xticklabels([f't={i*15}s' for i in oci_windows], fontsize=9)
ax.set_xlabel("Time (15s = one OCI Period-of-Validity window)", fontsize=10)
ax.set_ylabel("Number of UEs", fontsize=10)
ax.set_title("Attack Impact: UEs Rejected per OCI Window\n(token defense blocks forged OCI immediately)", fontsize=10)
ax.legend(fontsize=9, loc='center right')
ax.set_ylim(0, 17)

fig2.tight_layout()
fig2.savefig("/home/akansha/open5gs/fig2_cdf_timeline.pdf", bbox_inches='tight', dpi=150)
fig2.savefig("/home/akansha/open5gs/fig2_cdf_timeline.png", bbox_inches='tight', dpi=150)
print("Saved: fig2_cdf_timeline.pdf/png")
