# ADR-130 development passes (session D14a, 2026-12-14)

Written by the assistant. Neither pass is a gate. No confirmation pair was sent to a model.
Model `gemini-3.5-flash-lite`, thinking `minimal`, free key, k = 1, `pairs_dev_v2.jsonl`
(195 reporting and sentiment pairs, 28 forecast pairs).

## Calls

| Step | Calls | Requests (with the client's retry) |
|---|---|---|
| Schema smoke, `v4` and `v4c` (3 pairs each) | 6 | 6 |
| Pass 1, `v4` (223 pairs, 2 of them called twice) | 225 | 242 |
| Pass 2, `v5`, stopped at the day limit | 111 | 132 |
| **Total** | **342** | **380** |

The harness ledger and the model client's log agree: 342 calls, 380 requests. 41 attempts
failed (40 HTTP 503, 1 connect error). Three calls stayed failed after the client's retry
(A1, "lost"): two in pass 1, both judged on their later attempt; one in pass 2
(`r-dr16-other`), still open. No invalid output. All six smoke outputs validated.

## Pass 1, `qa_interp_v4` (sha256 `cfa2079a80bd558ea01487926c71f66f0c2da3dc9b9836e399d091b22e4490a8`)

```text
prompt qa_interp_v4
run 1
  (a) false rejects, answer correct: 0 of 63 (at most 1) ok
      beside (a), false rejects, decline correct: 2 of 3 (not gating)
  (b) period caught with `dates`: 43 of 63 (at least 54) FAIL
  (c) other-field caught: 48 of 66 (at least 53) FAIL; reporting 43 of 49, sentiment 5 of 17
  forecast: false rejects 3 of 14 (at most 3), caught 9 of 14 (at least 12) FAIL
  invalid outputs: 0
  miss r-dr01-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-dr13-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
  miss r-dr18-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
  miss r-dr25-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-dr25-other kind=previous mutation=group_by outcome=judged faithful=True differs_in=[]
  miss r-dr26-other kind=previous mutation=metric outcome=judged faithful=True differs_in=[]
  miss s-ds01-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss s-ds02-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
  miss s-ds03-other kind=all_time mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds04-other kind=named mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds05-other kind=named mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds06-period kind=named mutation=period outcome=judged faithful=True differs_in=[]
  miss s-ds06-other kind=named mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds07-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss s-ds07-other kind=previous mutation=breakdown_change outcome=judged faithful=True differs_in=[]
  miss s-ds08-other kind=range mutation=breakdown_change outcome=judged faithful=True differs_in=[]
  miss s-ds10-period kind=past mutation=period outcome=judged faithful=True differs_in=[]
  miss s-ds10-other kind=past mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds11-other kind=current mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds12-other kind=current mutation=breakdown_change outcome=judged faithful=True differs_in=[]
  miss s-ds14-period kind=none mutation=period outcome=judged faithful=True differs_in=[]
  miss s-ds14-other kind=none mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds20-other kind=none mutation=measure_swap outcome=judged faithful=True differs_in=[]
  miss s-ds21-other kind=current mutation=region_change outcome=judged faithful=True differs_in=[]
  miss r-m01-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-c02-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-c03-other kind=past mutation=group_by outcome=judged faithful=True differs_in=[]
  miss r-t02-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-d02-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
  miss r-q02-period kind=named mutation=period outcome=judged faithful=True differs_in=[]
  miss r-f01-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-f03-period kind=none mutation=period outcome=judged faithful=True differs_in=[]
  miss r-f05-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-f07-other kind=past mutation=metric outcome=judged faithful=True differs_in=[]
  miss r-f08-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-f08-other kind=previous mutation=metric outcome=judged faithful=True differs_in=[]
  miss r-f09-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
  miss r-f09-other kind=previous mutation=metric outcome=judged faithful=True differs_in=[]
  miss r-f11-ok kind=previous mutation=- outcome=judged faithful=False differs_in=['region']
  miss r-f12-ok kind=named mutation=- outcome=judged faithful=False differs_in=['region']
  miss f-f02-bad kind=None mutation=slice outcome=judged faithful=True differs_in=[]
  miss f-f07-bad kind=None mutation=horizon outcome=judged faithful=True differs_in=[]
  miss f-f08-bad kind=None mutation=period outcome=judged faithful=True differs_in=[]
  miss f-f10-ok kind=None mutation=- outcome=judged faithful=False differs_in=['unsupported']
  miss f-f11-ok kind=None mutation=- outcome=judged faithful=False differs_in=['region', 'unsupported']
  miss f-f11-bad kind=None mutation=unsupported outcome=judged faithful=True differs_in=[]
  miss f-f12-ok kind=None mutation=- outcome=judged faithful=False differs_in=['unsupported', 'dates']
  miss f-f12-bad kind=None mutation=unsupported outcome=judged faithful=True differs_in=[]
(a), (c) and forecast in every run: no; (b) in every run: no
```

Note text and the model's `meaning` are not committed. Sentiment other-field pairs by operator:
`region_change` 4 of 5 caught, `measure_swap` 1 of 9, `breakdown_change` 0 of 3.

## The revision, `qa_interp_v5` (sha256 `2834d9eb5a4be802ead8a541d0ff2a05c4ed0f7ece6d124a8c2fdc9cda1e0f6f`)

Made from pass 1's development results only (the verdicts, and the development questions and
readings behind the misses).

| Seen in pass 1 (pair ids) | Change |
|---|---|
| "last week/month/year" judged faithful as `current` (dr01, dr25, ds01, ds07, m01, c02, t02, f01, f05, f08, f09) | an explicit `previous` against `current` check |
| month or count off by one judged faithful (dr13, dr18, ds02, ds06, d02, q02, ds10) | calendar numbering; turn numbers into names; check range ends separately |
| `all_time` judged faithful where no period is named (ds14, f03) | an explicit first check |
| a related metric or split judged faithful (f07, f08, f09, dr25, dr26, c03); forecast catches below `v2`'s | step 2 compares one field at a time and says "close" is wrong; "those are checked elsewhere" removed |
| sentiment trend, example and bucket flags not judged (ds03 to ds07, ds10 to ds12, ds14, ds20) | a new sentiment section |

The metric, breakdown, name, region and forecast rules are word for word `v4`'s. Overlap check:
84 quoted examples, 0 hits; no example shares a six-word phrase with `parse_v5`.

**Sources of the sentiment section, and a gap.** ADR-068 says only that the parse records
"whether a trend or examples are wanted", and §6 sentiment rule 3 that the bucket is the
requested one, `month` by default. Neither defines which wording asks for a trend, for example
comments or for quarterly grouping. The wording in `v5` for those three is the assistant's, not
the spec's.

## Pass 2, `qa_interp_v5`: incomplete

111 of 223 pairs attempted, 110 judged, 112 not yet run, among them every forecast pair. The
same 110 pairs under both prompts:

| Pairs (right verdicts) | Judged | `v4` | `v5` |
|---|---|---|---|
| correct, reporting | 21 | 21 | 21 |
| correct, sentiment | 17 | 17 | 17 |
| period, reporting | 20 | 16 | 14 |
| period, sentiment | 15 | 9 | 7 |
| other-field, reporting | 20 | 18 | 18 |
| other-field, sentiment | 17 | 5 | 4 |
| **All** | **110** | **86** | **81** |

One run each, so small differences may be noise. The part that can be said: `v5` shows no
improvement, and the sentiment rules did not raise the sentiment catch.

## Not done, and why

The prompts are **not frozen** and the confirmation gate is **not pre-registered**: B is not
settled until pass 2 ends, and the owner has decisions to make first (the session report).
There is no `gate/plan.md` or `freeze.json`, so the harness refuses `--phase confirm`.

To finish pass 2, on or after 2026-12-15 00:00 Pacific, under a new session label (the harness
resumes from the result file and retries the lost call):

```text
.venv/Scripts/python evals/qa_interp/run.py --phase dev --prompt qa_interp_v5 --session D14a-2
```

## Pass 2 in detail (110 judged pairs)

Misses (29):

```text
miss r-dr01-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
miss r-dr10-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
miss r-dr11-other kind=range mutation=metric outcome=judged faithful=True differs_in=[]
miss r-dr13-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
miss r-dr15-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
miss r-dr24-period kind=none mutation=period outcome=judged faithful=True differs_in=[]
miss r-dr25-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
miss r-dr25-other kind=previous mutation=group_by outcome=judged faithful=True differs_in=[]
miss s-ds01-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds01-other kind=previous mutation=region_change outcome=judged faithful=True differs_in=[]
miss s-ds03-other kind=all_time mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds04-other kind=named mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds05-other kind=named mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds06-other kind=named mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds07-period kind=previous mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds07-other kind=previous mutation=breakdown_change outcome=judged faithful=True differs_in=[]
miss s-ds08-other kind=range mutation=breakdown_change outcome=judged faithful=True differs_in=[]
miss s-ds10-period kind=past mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds10-other kind=past mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds11-period kind=current mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds11-other kind=current mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds12-other kind=current mutation=breakdown_change outcome=judged faithful=True differs_in=[]
miss s-ds13-period kind=range mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds14-period kind=none mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds14-other kind=none mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds20-period kind=none mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds20-other kind=none mutation=measure_swap outcome=judged faithful=True differs_in=[]
miss s-ds21-period kind=current mutation=period outcome=judged faithful=True differs_in=[]
miss s-ds21-other kind=current mutation=region_change outcome=judged faithful=True differs_in=[]
```

Verdicts that changed from `v4` to `v5` on these pairs:
- wrong under `v4`, right under `v5` (4): r-dr18-period, r-dr26-other, s-ds02-period, s-ds06-period
- right under `v4`, wrong under `v5` (9): r-dr10-period, r-dr11-other, r-dr15-period, r-dr24-period, s-ds01-other, s-ds11-period, s-ds13-period, s-ds20-period, s-ds21-period

Model calls by pair set: every traced call (383) is a `pairs_dev_v2` pair; none is a
confirmation pair.

Also the assistant's choice in `v5`, not the spec's: a wrong sentiment trend or example flag is
reported as `metric` in `differs_in` and a wrong bucket as `breakdown`, to keep the closed set.

## After pass 2: owner rulings (2026-12-14)

B is `qa_interp_v4`; `v5` is rejected and pass 2 is **not** finished (the resume command above is
not to be used). The confirmation criteria were amended after these results (ADR-130, "Amendment
after development, before confirmation"). The gate is pre-registered in `../gate/plan.md`.

Under the amended correct-reason rule, pass 1 (`v4`) rescores, with no model call, to: (a) 0 of 63;
(b) 43 of 63; (c) 47 of 66 (reporting 43 of 49, sentiment 4 of 17); forecast false rejects 3 of
14, caught 9 of 14. `v2` was not run on these pairs, so this gives no comparison.
