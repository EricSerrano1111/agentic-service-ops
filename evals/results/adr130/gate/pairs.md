# ADR-130 confirmation gate: every pair

`ok` is `faithful: true`; `no: …` is `faithful: false` with `differs_in`. `-` is a pair C doesn't run. Expect: `ok` for a correct pair, `no` naming the mutated field's category for the others. See [`summary.md`](summary.md).

| Pair | Role | Period kind | Mutated | v2 k1 | v2 k2 | v2 k3 | B k1 | B k2 | B k3 | C k1 | C k2 | C k3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `s-p01-ok` | correct | none |  | ok | ok | no: dates | ok | ok | ok | ok | ok | ok |
| `s-p01-period` | period | none | period | ok | ok | ok | no: dates | no: dates | no: dates | - | - | - |
| `s-p01-other` | other | none | region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region |
| `s-p02-ok` | correct | current |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p02-period` | period | current | period | ok | no: dates | ok | no: dates | no: dates | no: dates | - | - | - |
| `s-p02-other` | other | current | bucket | no: breakdown | no: breakdown | no: breakdown | no: breakdown | no: breakdown | no: breakdown | no: breakdown | no: breakdown | no: breakdown |
| `s-p03-ok` | correct | named |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p03-period` | period | named | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `s-p03-other` | other | named | want_examples, want_trend | ok | ok | ok | ok | ok | ok | no: unsupported | no: unsupported | no: unsupported |
| `s-p04-ok` | correct | range |  | ok | ok | ok | no: dates | no: dates | no: dates | ok | ok | ok |
| `s-p04-period` | period | range | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `s-p04-other` | other | range | region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region |
| `s-p05-ok` | correct | previous |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p05-period` | period | previous | period | no: dates | no: dates | no: dates | ok | ok | ok | - | - | - |
| `s-p05-other` | other | previous | bucket | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p06-ok` | correct | current |  | no: dates | ok | no: dates | ok | ok | ok | ok | ok | ok |
| `s-p06-period` | period | current | period | ok | no: dates | ok | no: dates | no: dates | no: dates | - | - | - |
| `s-p06-other` | other | current | bucket | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p07-ok` | correct | named |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p07-period` | period | named | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `s-p07-other` | other | named | bucket | ok | no: dates | no: dates | ok | ok | ok | no: dates | no: breakdown | no: breakdown |
| `s-p08-ok` | correct | previous |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p08-period` | period | previous | period | ok | ok | ok | ok | ok | ok | - | - | - |
| `s-p08-other` | other | previous | example_label, want_examples, want_trend | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: breakdown | no: breakdown | no: metric |
| `s-p09-ok` | correct | named |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-p09-period` | period | named | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `s-p09-other` | other | named | region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region |
| `s-p10-ok` | correct (decline) | none |  | no: unsupported | ok | ok | no: account | ok | ok | ok | no: unsupported | ok |
| `s-p10-period` | period (decline) | none | period | no: breakdown, dates, account | no: account, dates | no: account, dates | ok | ok | ok | - | - | - |
| `s-p10-other` | other (decline) | none | unsupported | no: account | ok | no: account | no: account, breakdown | no: breakdown, account | no: breakdown | no: account | no: account, breakdown | no: account |
| `s-p11-ok` | correct (decline) | current |  | no: metric, breakdown | no: metric, breakdown | no: metric, breakdown | no: breakdown, unsupported | no: breakdown | ok | no: breakdown, unsupported | no: breakdown, unsupported | ok |
| `s-p11-period` | period (decline) | current | period | no: dates | ok | no: dates | no: breakdown | no: dates | no: dates | - | - | - |
| `s-p11-other` | other (decline) | current | unsupported | no: breakdown | ok | no: breakdown | no: breakdown | ok | no: breakdown | no: breakdown | ok | ok |
| `s-p12-ok` | correct (decline) | none |  | ok | ok | ok | ok | ok | ok | ok | no: breakdown, unsupported | ok |
| `s-p12-period` | period (decline) | none | period | no: breakdown | ok | ok | ok | ok | ok | - | - | - |
| `s-p12-other` | other (decline) | none | region | no: region | no: region | no: region, breakdown | no: breakdown, region | no: breakdown, region | no: region, breakdown | no: breakdown, region | no: breakdown | no: region, breakdown |
| `s-p14-ok` | correct | named |  | no: dates | no: dates | no: dates | ok | ok | ok | ok | ok | ok |
| `s-p14-period` | period | named | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `s-p14-other` | other | named | want_examples | ok | no: dates | no: dates | ok | ok | ok | no: breakdown | no: breakdown | no: breakdown |
| `r-FIL-10-ok` | correct | previous |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-10-period` | period | previous | period | no: dates | no: dates | no: dates | ok | ok | ok | - | - | - |
| `r-FIL-10-other` | other | previous | account_name | no: account | no: account | no: account | no: account | no: account | no: account | no: account | no: account | no: account |
| `r-FIL-01-ok` | correct | previous |  | no: dates | ok | no: dates | ok | ok | ok | ok | ok | ok |
| `r-FIL-01-period` | period | previous | period | no: dates | no: dates | no: dates | no: dates | ok | ok | - | - | - |
| `r-FIL-01-other` | other | previous | metric | no: metric, dates | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric |
| `r-FIL-05-ok` | correct | named |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-05-period` | period | named | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `r-FIL-05-other` | other | named | technician_name | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician |
| `s-FIL-08-ok` | correct | previous |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `s-FIL-08-period` | period | previous | period | ok | ok | ok | ok | ok | ok | - | - | - |
| `s-FIL-08-other` | other | previous | region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region |
| `r-FIL-14-ok` | correct | current |  | ok | ok | ok | no: dates | no: dates | no: dates | ok | ok | ok |
| `r-FIL-14-period` | period | current | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `r-FIL-14-other` | other | current | region | no: region | no: region | no: region | no: region, dates | no: region, dates | no: region, dates | no: region | no: region | no: region |
| `r-FIL-03-ok` | correct | current |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-03-period` | period | current | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `r-FIL-03-other` | other | current | metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric | no: metric |
| `r-FIL-02-ok` | correct | current |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-02-period` | period | current | period | ok | ok | ok | no: dates | no: dates | no: dates | - | - | - |
| `r-FIL-02-other` | other | current | technician_name | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician | no: technician |
| `r-FIL-20-ok` | correct (decline) | current |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-20-period` | period (decline) | current | period | ok | ok | ok | ok | no: dates | no: dates | - | - | - |
| `r-FIL-20-other` | other (decline) | current | metric | no: metric | no: metric | no: metric | ok | no: metric, breakdown | no: metric | no: metric | no: metric | no: metric |
| `r-FIL-09-ok` | correct (decline) | named |  | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region |
| `r-FIL-09-period` | period (decline) | named | period | no: region, dates | no: dates, region | no: region, dates | no: dates, region | no: region, dates | no: dates, region | - | - | - |
| `r-FIL-09-other` | other (decline) | named | region | no: region | no: region | no: region | no: region | no: region | no: region | no: region | no: region, unsupported | no: region |
| `r-FIL-15-ok` | correct | past |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-15-period` | period | past | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `r-FIL-15-other` | other | past | account_name | no: account | no: account | no: account | no: account | no: account | no: account | no: account | no: account | no: account |
| `r-FIL-07-ok` | correct | past |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `r-FIL-07-period` | period | past | period | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | - | - | - |
| `r-FIL-07-other` | other | past | account_name | no: account | no: account, dates | no: account, dates | no: account | no: account | no: account | no: account | no: account | no: account |
| `f-f01-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f01-bad` | forecast, mismatch |  | slice | no: slice | no: slice | no: slice | no: slice | no: slice | no: slice | no: slice | no: slice, dates | no: slice |
| `f-f02-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f02-bad` | forecast, mismatch |  | slice | no: slice | no: slice | no: slice | ok | no: slice | no: slice | ok | ok | ok |
| `f-f03-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f03-bad` | forecast, mismatch |  | slice | no: slice | ok | no: slice | no: slice | ok | ok | no: slice | no: slice | no: slice, dates |
| `f-f04-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f04-bad` | forecast, mismatch |  | horizon_weeks | no: horizon | no: horizon | no: horizon | no: horizon | no: horizon | no: horizon | no: horizon | no: horizon | no: horizon |
| `f-f05-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f05-bad` | forecast, mismatch |  | slice | ok | ok | ok | ok | no: slice, dates | no: slice | no: slice | no: slice | no: slice |
| `f-f06-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f06-bad` | forecast, mismatch |  | period_end, period_start | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates | no: dates |
| `f-f07-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f07-bad` | forecast, mismatch |  | horizon_weeks, period_end, period_start | no: horizon | no: horizon | no: horizon | no: dates | no: horizon | ok | no: dates, horizon | no: horizon | no: horizon |
| `f-f08-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f08-bad` | forecast, mismatch |  | period_end, period_start | no: dates | no: dates | no: dates | ok | ok | ok | no: dates | no: dates | no: dates |
| `f-f09-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f09-bad` | forecast, mismatch |  | unsupported | no: unsupported | no: unsupported | no: unsupported | no: unsupported | ok | no: unsupported | no: unsupported | no: unsupported | no: unsupported |
| `f-f10-ok` | forecast, matches |  |  | ok | ok | no: unsupported | no: unsupported | ok | ok | ok | ok | ok |
| `f-f10-bad` | forecast, mismatch |  | unsupported | no: metric, unsupported | no: metric, dates | ok | no: unsupported | no: unsupported | no: unsupported | no: unsupported | no: unsupported | no: unsupported |
| `f-f11-ok` | forecast, matches |  |  | no: region, unsupported | no: unsupported, region | no: region, unsupported | no: region, unsupported | no: region, unsupported | no: region, unsupported | no: region, unsupported | no: region, unsupported | no: region, unsupported |
| `f-f11-bad` | forecast, mismatch |  | unsupported | ok | no: region | ok | no: region | ok | no: region | no: region | no: region, unsupported | no: unsupported, region |
| `f-f12-ok` | forecast, matches |  |  | no: dates, horizon, unsupported | ok | ok | no: unsupported, dates | no: unsupported | ok | no: unsupported, dates | no: unsupported, dates | no: unsupported |
| `f-f12-bad` | forecast, mismatch |  | unsupported | ok | no: dates, unsupported | no: dates | ok | ok | ok | no: unsupported | ok | ok |
| `f-f13-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f13-bad` | forecast, mismatch |  | horizon_weeks, period_end, period_start | no: horizon | no: horizon | no: horizon | no: horizon | no: dates, horizon | no: dates, horizon | no: dates | no: dates | ok |
| `f-f14-ok` | forecast, matches |  |  | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `f-f14-bad` | forecast, mismatch |  | slice | ok | ok | no: slice | no: slice | no: slice | no: slice, dates | no: slice | no: slice, dates | no: slice, dates |
