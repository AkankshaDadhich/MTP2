#!/bin/bash
# Run N trials of a UERANSIM UE and collect timing statistics.
# Usage:
#   ./run_trials.sh <ue_config.yaml> <label> <N>
# Example:
#   ./run_trials.sh ../config/open5gs-ue.yaml "Normal" 10
#   ./run_trials.sh ../config/open5gs-ue5.yaml "Attack" 10

UERANSIM_DIR="$HOME/Videos/UERANSIM-20260410T105629Z-3-001/UERANSIM/build"
SCRIPT_DIR="$HOME/open5gs"
CONFIG="$1"
LABEL="${2:-test}"
TRIALS="${3:-10}"

echo "=== Running $TRIALS trials for: $LABEL ==="
echo "Config: $CONFIG"
echo ""

REG_TIMES=()
PDU_TIMES=()
TOTAL_TIMES=()
FAIL_TIMES=()
SUCCESS=0
FAILED=0

for i in $(seq 1 $TRIALS); do
    echo -n "Trial $i/$TRIALS ... "

    # Run UE for max 5 seconds, capture output
    OUTFILE=$(mktemp /tmp/ue_trial_XXXXXX.log)
    sudo timeout 5 "$UERANSIM_DIR/nr-ue" -c "$CONFIG" > "$OUTFILE" 2>&1

    # Parse with python script
    RESULT=$(python3 "$SCRIPT_DIR/measure_ue_timing.py" "$OUTFILE" 2>/dev/null)

    # Extract numbers
    REG=$(echo "$RESULT" | grep "Registration time" | grep -oP '[\d.]+(?= ms)')
    PDU=$(echo "$RESULT" | grep "PDU Session time" | grep -oP '[\d.]+(?= ms)')
    TOT=$(echo "$RESULT" | grep "Total" | grep -oP '[\d.]+(?= ms)')
    FAIL=$(echo "$RESULT" | grep "1st failure" | grep -oP '[\d.]+(?= ms)')
    OUTCOME=$(echo "$RESULT" | grep "Outcome" | grep -oP '(SUCCESS|FAILED)')

    if [ "$OUTCOME" = "SUCCESS" ]; then
        echo "✓ reg=${REG}ms  pdu=${PDU}ms  total=${TOT}ms"
        REG_TIMES+=($REG)
        PDU_TIMES+=($PDU)
        TOTAL_TIMES+=($TOT)
        SUCCESS=$((SUCCESS+1))
    else
        echo "✗ reg=${REG}ms  first_fail=${FAIL}ms"
        REG_TIMES+=($REG)
        FAIL_TIMES+=($FAIL)
        FAILED=$((FAILED+1))
    fi

    rm -f "$OUTFILE"
    sleep 2   # wait for UE to fully deregister before next trial
done

echo ""
echo "=== Summary: $LABEL ==="
echo "Successes: $SUCCESS / $TRIALS"
echo "Failures : $FAILED / $TRIALS"

# Compute mean using python
python3 - <<PYEOF
import statistics

reg   = [float(x) for x in "${REG_TIMES[*]}".split() if x]
pdu   = [float(x) for x in "${PDU_TIMES[*]}".split() if x]
total = [float(x) for x in "${TOTAL_TIMES[*]}".split() if x]
fail  = [float(x) for x in "${FAIL_TIMES[*]}".split() if x]

def fmt(lst, unit="ms"):
    if not lst: return "N/A"
    if len(lst) == 1: return f"{lst[0]:.1f} {unit}"
    return f"{statistics.mean(lst):.1f} ± {statistics.stdev(lst):.1f} {unit}"

print(f"  Registration time  : {fmt(reg)}")
if pdu:
    print(f"  PDU Session time   : {fmt(pdu)}")
    print(f"  Total connectivity : {fmt(total)}")
if fail:
    print(f"  Time to rejection  : {fmt(fail)}")
PYEOF
