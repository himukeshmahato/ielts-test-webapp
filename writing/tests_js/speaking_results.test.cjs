const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const window = {document: {getElementById: () => null}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../static/writing/speaking-results.js'), 'utf8'), {window});
const matches = window.IELTSSpeakingResults.matchingClip;
const expected = {questionKey: 'p1-0', saved: true, size: 1400, updatedAt: '2026-12-14T12:34:56.789Z'};
const stored = {...expected, blob: new Blob(['audio'])};

test('the submitted recording version can replay on the same browser', () => {
  assert.equal(matches(expected, stored), true);
});
test('a failed replacement cannot replay the previous persistent recording', () => {
  assert.equal(matches({...expected, saved: false}, stored), false);
  assert.equal(matches(expected, {...stored, updatedAt: '2026-12-14T12:30:00.000Z'}), false);
  assert.equal(matches(expected, {...stored, size: 500}), false);
});
test('missing metadata, another question and unavailable audio do not replay', () => {
  assert.equal(matches(expected, null), false);
  assert.equal(matches({...expected, updatedAt: ''}, stored), false);
  assert.equal(matches(expected, {...stored, questionKey: 'p1-1'}), false);
  assert.equal(matches(expected, {...stored, blob: null}), false);
  assert.equal(matches(expected, {...stored, saved: false}), false);
});
