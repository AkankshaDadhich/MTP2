import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import statistics
import numpy as np

no_token   = [45,49,58,52,47,71,71,69,67,77,74,71,67,74,67,69,59,86,73,76,67,72,65,66,58,56,80,72,51,50,61,70]
warm_ecdsa = [225,286,249,333,313,227,238,234,323,208,283,259,238,313,257,319,258,448,288,259,250,254,245,276,256]
cold       = 38091

nt_mean  = statistics.mean(no_token)
nt_std   = statistics.stdev(no_token)
w_mean   = statistics.mean(warm_ecdsa)
w_std    = statistics.stdev(warm_ecdsa)

# ── OPTION A: Log scale bar chart (clean, single figure) ─────────────────────
fig, ax = plt.subplots(figsize=(8, 5))

cats   = ['Stage 4\nNo-Token\nReject', 'Stage 4\nECDSA Warm\nVerify', 'Stage 4\nECDSA Cold\n(startup only)']
means  = [nt_mean, w_mean, cold]
errors = [nt_std,  w_std,  0]
colors = ['#FF9800', '#F44336', '#9C27B0']

bars = ax.bar(cats, means, color=colors, width=0.45,
              yerr=errors, capsize=6, log=True,
              error_kw={'linewidth': 1.5, 'ecolor': 'black'})

# Annotate each bar
for bar, val, err in zip(bars, means, errors):
    ax.text(bar.get_x() + bar.get_width()/2,
            val * 1.6,
            f'{val:.0f} ns\n({val/1000:.2f} µs)',
            ha='center', va='bottom', fontsize=9, fontweight='bold')

# Reference lines
ax.axhline(1000,    color='blue',  linestyle='--', alpha=0.5, linewidth=1, label='1 µs')
ax.axhline(1000000, color='green', linestyle='--', alpha=0.5, linewidth=1, label='1 ms')

ax.set_ylabel('Latency (nanoseconds, log scale)', fontsize=11)
ax.set_title('Stage 4 Token Enforcement Latency at AMF\n(log scale)', fontsize=12, fontweight='bold')
ax.legend(fontsize=9)
ax.set_ylim(10, 200000)
ax.yaxis.set_major_formatter(ticker.FuncFormatter(
    lambda x, _: f'{int(x):,} ns' if x < 1000 else f'{x/1000:.0f} µs'))

# Note about Stage 1/2
ax.text(0.5, -0.15,
    'Stage 1 & 2: TOKEN_DEFENSE_ENABLED=0 — no token overhead (not shown)',
    transform=ax.transAxes, ha='center', fontsize=8.5, color='gray', style='italic')

plt.tight_layout()
plt.savefig('plotA_log.png', dpi=150, bbox_inches='tight')
plt.show()
print("Plot A saved: /tmp/plotA_log.png")


# ── OPTION B: Two subplots — steady-state (left) + cold (right) ──────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5),
                                gridspec_kw={'width_ratios': [2, 1]})
fig.suptitle('Stage 4 ECDSA Token Verification Overhead at AMF', fontsize=13, fontweight='bold')

# Left: steady-state (no-token + warm) — this is what happens every second
cats1  = ['No-Token\nFast Reject\n(attacker)', 'ECDSA Warm\nVerify\n(token valid)']
means1 = [nt_mean, w_mean]
stds1  = [nt_std,  w_std]
cols1  = ['#FF9800', '#F44336']

b1 = ax1.bar(cats1, means1, color=cols1, width=0.4,
             yerr=stds1, capsize=8, error_kw={'linewidth':1.5})
for bar, val, std in zip(b1, means1, stds1):
    ax1.text(bar.get_x() + bar.get_width()/2, val + std + 5,
             f'{val:.0f} ± {std:.0f} ns', ha='center', fontsize=10, fontweight='bold')

ax1.set_ylabel('Latency (nanoseconds)', fontsize=11)
ax1.set_title('Steady-State Overhead\n(per OCI event)', fontsize=11)
ax1.set_ylim(0, 550)
ax1.axhline(1000, color='gray', linestyle='--', alpha=0.4, label='1 µs')
ax1.legend(fontsize=8)

# Shade background to highlight how small these are
ax1.set_facecolor('#f9f9f9')
ax1.text(0.5, 0.85, '< 1 µs', transform=ax1.transAxes,
         ha='center', fontsize=14, color='green', fontweight='bold', alpha=0.5)

# Right: cold start (happens only once)
ax2.bar(['ECDSA Cold\n(startup,\nfile load)'], [cold],
        color='#9C27B0', width=0.4)
ax2.text(0, cold + 300, f'{cold:,} ns\n(38 µs)', ha='center',
         fontsize=10, fontweight='bold')
ax2.set_ylabel('Latency (nanoseconds)', fontsize=11)
ax2.set_title('One-Time Initialization\n(process lifetime)', fontsize=11)
ax2.set_ylim(0, 45000)
ax2.set_facecolor('#fff8f8')
ax2.text(0.5, 0.85, 'Once only', transform=ax2.transAxes,
         ha='center', fontsize=12, color='purple', fontweight='bold', alpha=0.5)

# Arrow annotation on right plot
ax2.annotate('Never repeats\nafter startup',
             xy=(0, cold * 0.5), xytext=(0.6, cold * 0.6),
             fontsize=8, color='purple',
             arrowprops=dict(arrowstyle='->', color='purple', lw=1.2))

plt.tight_layout()
plt.savefig('plotB_subplots.png', dpi=150, bbox_inches='tight')
plt.show()
print("Plot B saved: /tmp/plotB_subplots.png")


# ── OPTION C: Box + scatter (best for showing distribution) ──────────────────
fig, ax = plt.subplots(figsize=(7, 5))

bp = ax.boxplot([no_token, warm_ecdsa],
                labels=['No-Token Fast Reject\n(attacker, n=32)', 'ECDSA Warm Verify\n(token present, n=25)'],
                patch_artist=True, widths=0.4,
                medianprops={'color':'black','linewidth':2.5},
                flierprops={'marker':'o','markersize':4,'alpha':0.5})
bp['boxes'][0].set_facecolor('#FFB74D')
bp['boxes'][1].set_facecolor('#EF5350')

# Overlay actual data points (jittered)
for i, d in enumerate([no_token, warm_ecdsa], 1):
    jitter = np.random.normal(0, 0.05, len(d))
    ax.scatter([i + j for j in jitter], d,
               alpha=0.6, s=20, color='black', zorder=5)
    ax.plot(i, statistics.mean(d), 'D', color='white',
            markeredgecolor='black', markersize=8, zorder=6,
            label=f'Mean={statistics.mean(d):.0f} ns' if i==1 else f'Mean={statistics.mean(d):.0f} ns')

ax.set_ylabel('Latency (nanoseconds)', fontsize=11)
ax.set_title('AMF Token Check Latency Distribution — Stage 4', fontsize=12, fontweight='bold')
ax.set_ylim(0, 550)
ax.legend(fontsize=9)

# Add text summary
ax.text(0.98, 0.95,
    f'No-Token: {nt_mean:.0f}±{nt_std:.0f} ns\nECDSA Warm: {w_mean:.0f}±{w_std:.0f} ns\nBoth < 1 µs',
    transform=ax.transAxes, ha='right', va='top', fontsize=9,
    bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

plt.tight_layout()
plt.savefig('plotC_box.png', dpi=150, bbox_inches='tight')
plt.show()
print("Plot C saved: /tmp/plotC_box.png")