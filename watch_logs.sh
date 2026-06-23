#!/bin/bash
# Opens 5 terminal windows watching all experiment-relevant logs.
# Run this AFTER start5g.sh in a separate terminal.
# Usage: ./watch_logs.sh

LOG=/home/akansha/open5gs/install/var/log/open5gs

echo "[*] Opening log watchers..."

# 1. NRF log — NSSF policy check, token issued/denied, latency
gnome-terminal --title="NRF" -- bash -c \
  "echo '=== NRF: NSSF policy + token issue ==='; \
   tail -f $LOG/nrf.log | grep --line-buffered -E 'NSSF|DENIED|AUTHORISED|latency|token|scope'; read"

# 2. AMF log — OCI blocked/stored, token verify, oracle check
gnome-terminal --title="AMF" -- bash -c \
  "echo '=== AMF: OCI enforcement + token verify ==='; \
   tail -f $LOG/amf.log | grep --line-buffered -E 'Token-AMF|OCI BLOCKED|STORED|Oracle|Cross-slice|overload'; read"

# 3. SCP log — token verify (second enforcement point)
gnome-terminal --title="SCP" -- bash -c \
  "echo '=== SCP: token verify (2nd enforcement point) ==='; \
   tail -f $LOG/scp.log | grep --line-buffered -E 'Token-SCP|STRIPPED|VALID'; read"

# 4. SMF-B log — overload trigger, OCI sent, token received
gnome-terminal --title="SMF-B (attacker)" -- bash -c \
  "echo '=== SMF-B: overload trigger + OCI send ==='; \
   tail -f $LOG/smf_B.log | grep --line-buffered -E 'OVERLOAD|Token-SMF|OCI|overload|rejection|Scope-Token|503'; read"

# 5. SMF-A log — legitimate SMF, token received from NRF
gnome-terminal --title="SMF-A (legit)" -- bash -c \
  "echo '=== SMF-A: token received from NRF ==='; \
   tail -f $LOG/smf_A.log | grep --line-buffered -E 'Token-SMF|scope.token|OVERLOAD|rejection|503'; read"

echo "[*] 5 log windows opened."
echo ""
echo "    NRF    → NSSF policy check + token issue/deny"
echo "    AMF    → OCI blocked/accepted + token verify"
echo "    SCP    → token verify (2nd enforcement point)"
echo "    SMF-B  → overload triggered + OCI header sent"
echo "    SMF-A  → token received from NRF at registration"
echo ""
echo "Also check: /var/log/open5gs/sbi_overload_headers.log"
echo "  (full OCI header dump every time SMF-B sends overload response)"
