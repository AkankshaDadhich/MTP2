#!/usr/bin/env python3
"""
Parse UERANSIM log output and extract timing measurements.
Usage:
    sudo ./nr-ue -c config.yaml 2>&1 | python3 measure_ue_timing.py
Or from a saved file:
    python3 measure_ue_timing.py ue_run.log
"""

import sys
import re
from datetime import datetime

LOG_FMT = r'\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3})\]'

MARKERS = {
    'reg_start':   'Sending Initial Registration',
    'reg_done':    'Initial Registration is successful',
    'pdu_start':   'Sending PDU Session Establishment Request',
    'pdu_success': 'PDU Session establishment is successful',
    'pdu_fail':    'SM forwarding failure',
    'tun_up':      'TUN interface',
}

def parse_ts(line):
    m = re.search(LOG_FMT, line)
    if m:
        return datetime.strptime(m.group(1), '%Y-%m-%d %H:%M:%S.%f')
    return None

def analyze(lines):
    times = {}
    for line in lines:
        ts = parse_ts(line)
        if ts is None:
            continue
        for key, marker in MARKERS.items():
            if marker in line and key not in times:
                times[key] = ts

    results = {}

    if 'reg_start' in times and 'reg_done' in times:
        results['registration_ms'] = (
            times['reg_done'] - times['reg_start']
        ).total_seconds() * 1000

    if 'pdu_start' in times and 'pdu_success' in times:
        results['pdu_session_ms'] = (
            times['pdu_success'] - times['pdu_start']
        ).total_seconds() * 1000
        results['outcome'] = 'SUCCESS'

    elif 'pdu_start' in times and 'pdu_fail' in times:
        results['pdu_session_ms'] = None
        results['time_to_first_failure_ms'] = (
            times['pdu_fail'] - times['pdu_start']
        ).total_seconds() * 1000
        results['outcome'] = 'FAILED'

    if 'reg_start' in times and 'tun_up' in times:
        results['total_connectivity_ms'] = (
            times['tun_up'] - times['reg_start']
        ).total_seconds() * 1000

    return results

def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            lines = f.readlines()
    else:
        lines = sys.stdin.readlines()

    r = analyze(lines)

    print("\n=== UE Timing Results ===")
    print(f"  Registration time   : {r.get('registration_ms', 'N/A'):.1f} ms")

    if r.get('outcome') == 'SUCCESS':
        print(f"  PDU Session time    : {r.get('pdu_session_ms', 'N/A'):.1f} ms")
        print(f"  Total (reg+PDU)     : {r.get('total_connectivity_ms', 'N/A'):.1f} ms")
        print(f"  Outcome             : SUCCESS ✓")
    else:
        print(f"  PDU Session time    : FAILED")
        print(f"  Time to 1st failure : {r.get('time_to_first_failure_ms', 'N/A'):.1f} ms")
        print(f"  Outcome             : REJECTED ✗")
    print()

if __name__ == '__main__':
    main()
