#!/usr/bin/env bash
# read-only poll: new ops-db operation after $1 (UTC), DONE, then two consecutive reads of $2 (e.g. "RUNNABLE ALWAYS")
SINCE="$1"; WANT="$2"; OUT="$3"; P=a2a-agentic-service-ops-gcp
end=$(( $(date +%s) + 1200 )); ok=0; done_seen=0
while [ $(date +%s) -lt $end ]; do
  now=$(date -u +%H:%M:%SZ)
  op=$(gcloud sql operations list --instance ops-db --project $P --limit 1 --format "value(operationType,status,startTime,endTime)" 2>&1)
  st=$(gcloud sql instances describe ops-db --project $P --format "value(state,settings.activationPolicy)" 2>&1 | tr '\t' ' ')
  echo "$now | op: $op | state: $st" >> "$OUT"
  opstart=$(echo "$op" | awk '{print $3}')
  if [[ "$opstart" > "$SINCE" ]] && echo "$op" | grep -q "DONE"; then done_seen=1; fi
  if [ $done_seen = 1 ] && [ "$st" = "$WANT" ]; then ok=$((ok+1)); else ok=0; fi
  if [ $ok -ge 2 ]; then echo "$now | RESULT: new op DONE and two consecutive '$WANT'" >> "$OUT"; exit 0; fi
  sleep 30
done
echo "$(date -u +%H:%M:%SZ) | RESULT: TIMEOUT after 20 min" >> "$OUT"; exit 1
