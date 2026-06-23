#!/bin/bash
# Start all 5G SA services needed for OCI attack/defense experiments.
# Usage:  ./start5g.sh          (starts everything)
#         ./start5g.sh stop     (kills everything)

BASE=/home/akansha/open5gs
BIN=$BASE/install/bin
CFG=$BASE/install/etc/open5gs
LOG=$BASE/install/var/log/open5gs

case "$1" in
stop)
    echo "[*] Killing all open5gs processes..."
    sudo pkill -f open5gs-
    sleep 2
    echo "[*] Done."
    exit 0
    ;;
status)
    echo "[*] Running open5gs processes:"
    pgrep -a -f open5gs- | grep -v grep || echo "    None running"
    echo ""
    echo "[*] Ports in use:"
    ss -tlnp | grep 7777 | awk '{print "   ", $4}'
    exit 0
    ;;
esac

# Kill any stale processes first
echo "[*] Cleaning up stale processes..."
sudo pkill -f open5gs- 2>/dev/null
sleep 2

# Check ports are free
if ss -tlnp | grep -q "127.0.0.10:7777"; then
    echo "[!] Port 7777 still in use. Run: sudo fuser -k 7777/tcp"
    exit 1
fi

echo "[*] Starting 5G core services..."

# 1. NRF — everything registers here first
sudo $BIN/open5gs-nrfd &
sleep 1

# 2. SCP — proxy for NF-to-NF communication
sudo $BIN/open5gs-scpd &
sleep 1

# 3. UDR — database, UDM depends on it
sudo $BIN/open5gs-udrd &
sleep 1

# 4. UDM — subscriber data
sudo $BIN/open5gs-udmd &
sleep 1

# 5. AUSF — authentication
sudo $BIN/open5gs-ausfd &
sleep 1

# 6. PCF — policy
sudo $BIN/open5gs-pcfd &
sleep 1

# 7. BSF — binding support
sudo $BIN/open5gs-bsfd &
sleep 1

# 8. AMF — access management (has ORACLE+TOKEN defense)
sudo $BIN/open5gs-amfd &
sleep 1

# 9. SMF-A — legitimate SMF, serves slice sd=000001 (10.45.x.x)
sudo $BIN/open5gs-smfd -c $CFG/smf_A.yaml &
sleep 1

# 10. SMF-B — attacker SMF, serves slice sd=000002 (10.46.x.x)
sudo $BIN/open5gs-smfd -c $CFG/smf_B.yaml &
sleep 1

# 11. UPF-A — user plane for SMF-A
sudo $BIN/open5gs-upfd -c $CFG/upf_A.yaml &
sleep 1

# 12. UPF-B — user plane for SMF-B
sudo $BIN/open5gs-upfd -c $CFG/upf_B.yaml &
sleep 2

echo ""
echo "[*] All services started. Waiting 5s for NRF registrations..."
sleep 5

echo ""
echo "[*] Registered NFs:"
curl -s http://127.0.0.10:7777/nnrf-nfm/v1/nf-instances 2>/dev/null | \
    grep -o '"nfType":"[^"]*"' | sort | uniq -c | sort -rn || \
    echo "    (curl failed — check if NRF is up)"

echo ""
echo "[*] 5G core is ready."
echo "    Logs: $LOG/"
echo "    Stop: ./start5g.sh stop"
