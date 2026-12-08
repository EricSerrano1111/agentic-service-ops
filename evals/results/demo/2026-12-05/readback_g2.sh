#!/usr/bin/env bash
# read-only G2 readback (H3 a-d + revision/traffic/export compare against .local/d8/before)
P=a2a-agentic-service-ops-gcp; R=us-central1; T0=$(tr -d '\r' < .local/d8/t0.txt)
echo "# G2 readback at $(date -u +%Y-%m-%dT%H:%M:%SZ), t0=$T0"
mkdir -p .local/d8/raised
for s in ops-gateway ops-orchestrator ops-reporting ops-sentiment ops-forecast ops-qa; do
  echo "=== $s"
  gcloud run services describe $s --region $R --project $P --format "value(status.latestReadyRevisionName,spec.traffic)"
  gcloud run services describe $s --region $R --project $P --format "yaml(metadata.annotations,spec.template.metadata.annotations)" | grep -i scale
  gcloud run revisions list --service $s --region $R --project $P --format "value(metadata.name)" > .local/d8/raised/$s-revs.txt
  gcloud run services describe $s --region $R --project $P --format export > .local/d8/raised/$s.yaml
  echo "revisions: $(diff -q .local/d8/before/$s-revs.txt .local/d8/raised/$s-revs.txt >/dev/null && echo same || echo DIFFERENT)"
  echo "export diff vs G0:"; diff .local/d8/before/$s.yaml .local/d8/raised/$s.yaml | sed 's/^/    /'
done
echo "=== (b) MANUAL_OR_CUSTOMER_MIN_INSTANCE start lines"
gcloud logging read "resource.type=\"cloud_run_revision\" AND log_id(\"run.googleapis.com/varlog/system\") AND textPayload:\"Starting new instance\" AND timestamp>=\"$T0\"" --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,textPayload)' | cut -c1-160
for w in succeeded failed; do echo "=== (c) probe $w"; gcloud logging read "resource.type=\"cloud_run_revision\" AND log_id(\"run.googleapis.com/varlog/system\") AND textPayload:\"STARTUP HTTP probe $w\" AND timestamp>=\"$T0\"" --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,textPayload)' | cut -c1-200; done
echo "=== (d) shutdown lines"
gcloud logging read "resource.type=\"cloud_run_revision\" AND jsonPayload.msg=\"Shutting down\" AND timestamp>=\"$T0\"" --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name)'
echo "=== end"
