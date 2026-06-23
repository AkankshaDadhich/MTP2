#!/bin/bash
# Update gNB and UE config IPs in one command.
# Copy this file to:  ~/Videos/UERANSIM-.../UERANSIM/config/
#
# Usage:
#   ./ueransim_setup.sh                    — auto-detect gNB IP, prompt for AMF IP
#   ./ueransim_setup.sh <AMF_IP>           — auto-detect gNB IP, use given AMF IP
#   ./ueransim_setup.sh <AMF_IP> <GNB_IP>  — use both IPs explicitly

# ---- Detect current IPs ----
CURRENT_GNB_IP=$(grep -h "linkIp:" open5gs-gnb.yaml open5gs-gnb2.yaml 2>/dev/null | grep -v "^#" | awk '{print $2}' | head -1)
CURRENT_AMF_IP=$(grep -h "address:" open5gs-gnb.yaml open5gs-gnb2.yaml 2>/dev/null | grep -v "^#" | awk '{print $2}' | head -1)

echo "========================================"
echo " UERANSIM Config IP Updater"
echo "========================================"
echo " Current gNB IP : ${CURRENT_GNB_IP:-not found}"
echo " Current AMF IP : ${CURRENT_AMF_IP:-not found}"
echo ""

# ---- Get new IPs ----
# New gNB IP: use arg 2 or auto-detect from this machine
if [ -n "$2" ]; then
    NEW_GNB_IP="$2"
else
    NEW_GNB_IP=$(ip route get 1.1.1.1 2>/dev/null | grep -oP 'src \K\S+')
    if [ -z "$NEW_GNB_IP" ]; then
        NEW_GNB_IP=$(hostname -I | awk '{print $1}')
    fi
fi

# New AMF IP: use arg 1 or prompt
if [ -n "$1" ]; then
    NEW_AMF_IP="$1"
else
    echo -n " Enter new AMF IP (5GC PC): "
    read NEW_AMF_IP
fi

if [ -z "$NEW_AMF_IP" ] || [ -z "$NEW_GNB_IP" ]; then
    echo "[!] Could not determine IPs. Exiting."
    exit 1
fi

echo ""
echo " New gNB IP : $NEW_GNB_IP"
echo " New AMF IP : $NEW_AMF_IP"
echo ""
echo -n " Apply changes? [y/N]: "
read CONFIRM
[ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ] && echo "Cancelled." && exit 0

echo ""
echo "[*] Updating gNB config files..."

# Update gNB config files (linkIp, ngapIp, gtpIp, amfConfigs address)
for f in open5gs-gnb.yaml open5gs-gnb2.yaml; do
    [ ! -f "$f" ] && continue
    if [ -n "$CURRENT_GNB_IP" ]; then
        sed -i "s|${CURRENT_GNB_IP}|${NEW_GNB_IP}|g" "$f"
    fi
    if [ -n "$CURRENT_AMF_IP" ]; then
        sed -i "s|${CURRENT_AMF_IP}|${NEW_AMF_IP}|g" "$f"
    fi
    echo "    Updated $f"
done

echo "[*] Updating UE config files (gnbSearchList)..."

# Update all UE config files (gnbSearchList IP)
for f in open5gs-ue.yaml open5gs-ue[0-9]*.yaml; do
    [ ! -f "$f" ] && continue
    if [ -n "$CURRENT_GNB_IP" ]; then
        sed -i "s|${CURRENT_GNB_IP}|${NEW_GNB_IP}|g" "$f"
        echo "    Updated $f"
    fi
done

echo ""
echo "[*] Done! Verify:"
echo "    grep -h 'linkIp\|address\|gnbSearch' open5gs-gnb.yaml open5gs-ue.yaml"
echo ""
grep -h "linkIp\|ngapIp\|gtpIp\|address:\|gnbSearch" open5gs-gnb.yaml open5gs-ue.yaml 2>/dev/null | grep -v "^#" | grep -v "^$"
