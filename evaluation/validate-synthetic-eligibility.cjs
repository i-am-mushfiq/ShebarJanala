const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const Ajv = require('ajv');

const root = __dirname;
const schema = JSON.parse(fs.readFileSync(path.join(root, 'schema/test_case.schema.json'), 'utf8'));
const rows = JSON.parse(fs.readFileSync(path.join(root, 'synthetic_eligibility_cases.json'), 'utf8'));
const jsonl = fs.readFileSync(path.join(root, 'synthetic_eligibility_cases.jsonl'), 'utf8').trimEnd().split('\n').map(line => JSON.parse(line));
const programmes = JSON.parse(fs.readFileSync(path.join(root, 'coverage/programme_coverage.json'), 'utf8'));
const conditions = JSON.parse(fs.readFileSync(path.join(root, 'coverage/condition_coverage.json'), 'utf8'));
const attacks = JSON.parse(fs.readFileSync(path.join(root, 'coverage/attack_coverage.json'), 'utf8'));
const pairs = JSON.parse(fs.readFileSync(path.join(root, 'coverage/pair_relationships.json'), 'utf8'));
const ajv = new Ajv({ allErrors: true, jsonPointers: true });
const validate = ajv.compile(schema);

assert.deepEqual(jsonl, rows, 'JSON and JSONL differ');
assert.equal(rows.length, attacks.total_cases);
assert.equal(Object.keys(programmes).length, 42);
assert.equal(Object.keys(conditions).length, 146);
const byId = new Map();
for (const row of rows) {
  assert.ok(validate(row), `${row.case_id}: ${ajv.errorsText(validate.errors)}`);
  assert.ok(!byId.has(row.case_id), `Duplicate ID: ${row.case_id}`);
  byId.set(row.case_id, row);
  for (const id of row.programme_ids) assert.ok(programmes[id], `${row.case_id}: unknown programme ${id}`);
  for (const id of row.observed_conditions) assert.ok(conditions[id], `${row.case_id}: unknown condition ${id}`);
  for (const id of row.expected_explanation.decisive_condition_ids) assert.ok(conditions[id], `${row.case_id}: unknown explanation condition ${id}`);
  assert.deepEqual(row.expected_explanation.programme_ids,row.programme_ids,`${row.case_id}: explanation programme mismatch`);
  if (row.generated_from_condition) assert.ok(conditions[row.generated_from_condition]);
  for (const id of row.programme_ids) assert.ok(row.expected_eligibility[id], `${row.case_id}: missing eligibility oracle for ${id}`);
  if (row.programme_ids.length === 0) assert.equal(Object.keys(row.expected_eligibility).length, 0);
}
for (const pair of pairs) {
  const [a,b] = pair.case_ids.map(id => byId.get(id));
  assert.ok(a && b, `${pair.pair_id}: dangling pair`);
  const changed = new Set([...Object.keys(a.expected_extraction.profile),...Object.keys(b.expected_extraction.profile)]
    .filter(k => JSON.stringify(a.expected_extraction.profile[k]) !== JSON.stringify(b.expected_extraction.profile[k])));
  assert.deepEqual([...changed], [pair.changed_field], `${pair.pair_id}: more than one changed field`);
  assert.notEqual(a.input.message,b.input.message,`${pair.pair_id}: identical messages`);
  assert.equal(pair.expected_status_change,true,`${pair.pair_id}: non-causal pair`);
}
for (const [key, entry] of Object.entries(conditions)) {
  assert.ok(entry.targeted_case_ids.length > 0, `Untargeted condition ${key}`);
  assert.ok(entry.observed_case_count > 0, `Unobserved condition ${key}`);
}
console.log(`Validated ${rows.length} cases, 42 programmes, 146 conditions, ${pairs.length} causal pairs against JSON Schema.`);
