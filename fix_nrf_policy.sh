#!/bin/bash
# Fix: add nssf_policy to installed nrf.yaml and restart NRF so tokens are issued.
# Run as: sudo bash fix_nrf_policy.sh

NRF_YAML=/home/akansha/open5gs/install/etc/open5gs/nrf.yaml

if grep -q "nssf_policy" "$NRF_YAML"; then
    echo "[OK] nssf_policy already present in $NRF_YAML"
else
    echo "[*] Adding nssf_policy section to $NRF_YAML..."
    cat >> "$NRF_YAML" << 'POLICY'

  nssf_policy:
    - smf_addr: 127.0.0.4
      sst: 1
      sd: 000001
      dnn: internet
    - smf_addr: 127.0.0.24
      sst: 1
      sd: 000002
      dnn: internet
POLICY
    echo "[OK] nssf_policy added."
fi

echo ""
echo "[*] Truncating amf.log for a clean experiment run..."
truncate -s 0 /home/akansha/open5gs/install/var/log/open5gs/amf.log
truncate -s 0 /home/akansha/open5gs/install/var/log/open5gs/nrf.log
truncate -s 0 /home/akansha/open5gs/install/var/log/open5gs/smf_A.log
truncate -s 0 /home/akansha/open5gs/install/var/log/open5gs/smf_B.log
echo "[OK] Logs truncated."

echo ""
echo "Now restart the 5G stack (or at minimum NRF + SMF-A + SMF-B):"
echo "  sudo systemctl restart open5gs-nrfd"
echo "  sudo systemctl restart open5gs-smfd-A   # or whatever your unit names are"
echo ""
echo "Then trigger OCI from SMF-A (legitimate SMF)."
echo "Watch for: [NSSF-NRF] AUTHORISED in nrf.log"
echo "           [Token-AMF] OCI AUTHORISED in amf.log"
