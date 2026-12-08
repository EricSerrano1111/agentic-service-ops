"""Rewrites .local/d7/ledger.jsonl with Q1 and Q2 (one JSON object per line, UTF-8, no BOM)."""

import json
from pathlib import Path

ENTRIES = [
    {
        "n": 1,
        "clock_ct": "20:49:23",
        "question": "What was SLA compliance in the Northeast last month?",
        "route": "reporting",
        "status": "answered",
        "qa": "verified (gateway log qa_status=verified; page verification line owner-read: 'figures checked')",
        "browser_s": 51.3,
        "gateway_ms": 51249,
        "orch_ms": 42744,
        "model_calls": 3,
        "interpreted_as": "shown; owner-read as 'reporting'; full text not transcribed (demo machine, no copy/paste)",
        "first_line": "owner-read: 88.13% SLA compliance, Northeast, 141 of 160 dispatched requests",
        "new_starts": [
            "orchestrator start 02:49:23.922Z, probe ok 02:49:32.140Z (8.2 s, 3 attempts)",
            "reporting start 02:49:34.449Z, mcp-incidents probe ok 02:49:46.152Z (11.7 s, 4 attempts), "
            "agent-reporting probe ok 02:49:57.566Z (23.1 s, 4 attempts)",
            "qa start 02:49:59.163Z, probe ok 02:50:13.720Z (14.6 s, 5 attempts)",
        ],
        "gateway_warm": "yes: started 02:46:52Z by the owner's page load (not crawler traffic); "
        "exchange ok owner-laptop-6 02:46:59Z",
        "probe_failures": "none logged",
        "match": "matched",
    },
    {
        "n": 2,
        "clock_ct": "20:56:05",
        "question": "What was the overall incident rate from September 2023 through August 2026?",
        "route": "reporting",
        "status": "refused (HTTP 422 invalid_range; reporting: tool rejected input, task failed code=invalid_range)",
        "qa": "none (refused before QA)",
        "browser_s": 1.9,
        "gateway_ms": 1773,
        "orch_ms": 1616,
        "model_calls": 2,
        "new_starts": [],
        "message": "owner-read as 'date range out of question'; the gateway's fixed text for invalid_range is "
        "'The date range in the question can't be answered. Please check the dates and try again.' "
        "(services/api_gateway/src/api_gateway/app.py:49-51); owner to confirm",
        "interpreted_as": "owner to confirm none shown (a 422 refusal carries no interpretation)",
        "first_line": "(the refusal message)",
        "match": "matched: refused, invalid_range, no figure (L-113 (a); first deployed observation on this build)",
    },
]

out = Path(__file__).with_name("ledger.jsonl")
out.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in ENTRIES), encoding="utf-8")
print(f"wrote {len(ENTRIES)} entries")
