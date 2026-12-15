// Run with `node --test`: the shape of web/data/data_models.json, which the /data-and-models/
// page reads. The values are checked against their sources by tests/unit/test_data_models_data.py.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const data = JSON.parse(readFileSync(new URL("../data/data_models.json", import.meta.url), "utf8"));
const SCOPES = ["data", "access", "classifier", "forecast", "deployed"];
const ROLES = ["figure", "designed", "recovered", "pass_mark"];

test("every figure carries its source, hash, locator and scope", () => {
  const entries = Object.entries(data.figures);
  assert.ok(entries.length > 0);
  for (const [id, f] of entries) {
    assert.ok(f.text, id);
    assert.match(f.source, /^[\w./-]+$/, id);
    assert.match(f.sha256, /^[0-9a-f]{64}$/, id);
    assert.ok(["file", "line"].includes(f.hashed), id);
    assert.ok(f.locator?.kind, id);
    assert.ok(Array.isArray(f.located), id);
    assert.ok(SCOPES.includes(f.scope), id);
    assert.ok(ROLES.includes(f.role), id);
  }
});

test("every row of the designed-against-recovered table names figures that exist", () => {
  assert.ok(data.signals.length > 0);
  for (const row of data.signals) {
    assert.ok(data.figures[row.recovered], row.id);
    assert.equal(data.figures[row.recovered].role, "recovered", row.id);
    if (row.designed) assert.equal(data.figures[row.designed].role, "designed", row.id);
    if (row.pass_mark) assert.equal(data.figures[row.pass_mark].role, "pass_mark", row.id);
    assert.ok(row.designed || row.pass_mark, `${row.id} has nothing to compare against`);
    assert.ok(row.sources.length > 0, row.id);
  }
});

test("the served combinations exist, and the access section holds its claims", () => {
  for (const id of data.served) assert.ok(data.figures[id], id);
  assert.equal(data.access.agents.length, 4);
  assert.deepEqual(
    data.access.agents.map((a) => a.key),
    ["reporting", "sentiment", "forecast", "qa"],
  );
  assert.equal(data.access.locator.kind, "derived");
  assert.match(data.access.sha256, /^[0-9a-f]{64}$/);
  assert.equal(data.access.claims.length, 3);
  for (const claim of data.access.claims) assert.equal(claim.holds, true, claim.id);
});
