'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const Flow = require('../static/writing/speaking-flow.js');

const config = {
  testId: 41, title: 'Original speaking practice', mode: 'practice', parts: [1, 2, 3],
  part1: ['Where do you live?', 'What is interesting about your area?'],
  part2: {topic: 'Describe a useful skill you learned.', bullets: ['what it was', 'how you learned it'], closing: 'Explain why it was useful.'},
  part3: ['How do people learn new skills?', 'Should schools teach practical skills?'],
};
const sessionId = '845b15dd-6ff1-499b-b8f3-b99c2b12859e';
const make = (patch = {}) => { const c = {...config, ...patch}; return {c, rows: Flow.questions(c)}; };

test('selected parts keep canonical question keys and preserve server answer indices', () => {
  const {c, rows} = make({parts: [3, 3, 2, 99]});
  assert.deepEqual(Flow.parts(c), [2, 3]);
  assert.deepEqual(rows.map(q => q.key), ['p2', 'p3-0', 'p3-1']);
  assert.deepEqual(Flow.answerArrays(c, {'p2': 'A skill', 'p3-1': 'Schools can help'}), {
    part1: ['', ''], part2: 'A skill', part3: ['', 'Schools can help'],
  });
});

test('simulation always includes all three parts and its fixed sitting limit', () => {
  const {c, rows} = make({mode: 'simulation', parts: [2], durationSeconds: 0});
  const draft = Flow.create(c, rows, sessionId);
  assert.deepEqual(draft.parts, [1, 2, 3]);
  assert.equal(draft.durationSeconds, 780);
  draft.durationSeconds = 0;
  assert.equal(Flow.restore(draft, c, rows).durationSeconds, 780);
});

test('resumption requires the same test, mode, selected parts and bounded session identifier', () => {
  const {c, rows} = make();
  const draft = Flow.create(c, rows, sessionId);
  assert.ok(Flow.restore(draft, c, rows));
  assert.equal(Flow.restore({...draft, testId: 42}, c, rows), null);
  assert.equal(Flow.restore({...draft, mode: 'simulation'}, c, rows), null);
  assert.equal(Flow.restore({...draft, parts: [2]}, c, rows), null);
  assert.equal(Flow.restore({...draft, sessionId: 'x'.repeat(65)}, c, rows), null);
  assert.equal(Flow.restore({...draft, sessionId: 'x'.repeat(7)}, c, rows), null);
  assert.equal(Flow.restore({...draft, sessionId: '../../other-user'}, c, rows), null);
});

test('restoration allows only questions in this sitting and preserves remaining preparation', () => {
  const {c, rows} = make({parts: [2]});
  const draft = Flow.create(c, rows, sessionId);
  Object.assign(draft, {phase: 'paused', resumePhase: 'preparation', phaseRemaining: 19.5,
    answers: {p2: 'My answer', 'p1-0': 'Not selected'}, completed: ['p1-0', 'p2', 'p2'],
    flagged: ['p3-0', 'p2'], partRemaining: {1: -3, 2: 9999, 3: 'not a number'},
  });
  const restored = Flow.restore(draft, c, rows);
  assert.deepEqual(restored.answers, {p2: 'My answer'});
  assert.deepEqual(restored.completed, ['p2']);
  assert.deepEqual(restored.flagged, ['p2']);
  assert.equal(restored.phaseRemaining, 19.5);
  assert.equal(restored.resumePhase, 'preparation');
  assert.deepEqual(restored.partRemaining, {1: 0, 2: 180, 3: 300});
});

test('per-question simulation pacing stays inside remaining part time', () => {
  for (const part of [1, 3]) {
    for (const remaining of [0, 0.5, 3, 10, 40, 270, 300]) {
      for (const left of [1, 2, 6, 9]) {
        const seconds = Flow.responseSeconds({part}, remaining, left, true);
        assert.ok(seconds >= 0 && seconds <= remaining, `${part}: ${remaining} remaining, ${left} questions`);
      }
    }
  }
  assert.equal(Flow.responseSeconds({part: 2}, 180, 1, false), 120);
  assert.equal(Flow.responseSeconds({part: 1}, 270, 9, false), 0);
});

test('microphone calibration requires an actual quiet sample and clear voice', () => {
  assert.equal(Flow.calibrateLevels([], [0.2, 0.2, 0.2, 0.2]).passed, false);
  assert.equal(Flow.calibrateLevels([0.01, 0.01, 0.02], [0.01, 0.01, 0.01, 0.01]).passed, false);
  assert.equal(Flow.calibrateLevels([0.15, 0.14, 0.16], [0.5, 0.5, 0.5, 0.5]).passed, false);
  const clear = Flow.calibrateLevels([0.004, 0.008, 0.006, 0.01], [0.12, 0.13, 0.15, 0.17]);
  assert.equal(clear.passed, true);
  assert.ok(clear.threshold >= 0.027 && clear.threshold <= 0.135);
});

test('hands-free advancement never treats initial silence as an answer', () => {
  let activity;
  for (let now = 0; now <= 60000; now += 100) {
    activity = Flow.voiceActivity(activity, 0.01, now, 0.04, 5);
    assert.equal(activity.hasSpeech, false);
    assert.equal(activity.complete, false);
  }
});

test('a single noise spike cannot complete an answer', () => {
  let activity = Flow.voiceActivity(null, 0, 0, 0.04, 5);
  activity = Flow.voiceActivity(activity, 0.9, 100, 0.04, 5);
  for (let now = 200; now <= 10000; now += 100) activity = Flow.voiceActivity(activity, 0, now, 0.04, 5);
  assert.equal(activity.hasSpeech, false);
  assert.equal(activity.complete, false);
});

test('sustained voice followed by the selected silence completes an answer once', () => {
  let activity = Flow.voiceActivity(null, 0, 0, 0.04, 7);
  for (let now = 100; now <= 1000; now += 100) activity = Flow.voiceActivity(activity, 0.15, now, 0.04, 7);
  assert.equal(activity.hasSpeech, true);
  for (let now = 1100; now < 8000; now += 100) {
    activity = Flow.voiceActivity(activity, 0, now, 0.04, 7);
    assert.equal(activity.complete, false);
  }
  activity = Flow.voiceActivity(activity, 0, 8000, 0.04, 7);
  assert.equal(activity.complete, true);
  assert.equal(activity.remainingSeconds, 0);
});

test('speaking again resets the silence wait and separate answers use fresh detectors', () => {
  let activity = Flow.voiceActivity(null, 0, 0, 0.04, 5);
  for (let now = 100; now <= 1000; now += 100) activity = Flow.voiceActivity(activity, 0.15, now, 0.04, 5);
  for (let now = 1100; now <= 5000; now += 100) activity = Flow.voiceActivity(activity, 0, now, 0.04, 5);
  activity = Flow.voiceActivity(activity, 0.15, 5100, 0.04, 5);
  activity = Flow.voiceActivity(activity, 0.15, 5200, 0.04, 5);
  activity = Flow.voiceActivity(activity, 0, 6000, 0.04, 5);
  assert.equal(activity.complete, false);
  assert.equal(activity.lastVoice, 5200);
  const nextAnswer = Flow.voiceActivity(null, 0, 20000, 0.04, 5);
  assert.equal(nextAnswer.hasSpeech, false);
  assert.equal(nextAnswer.complete, false);
});

test('downloadable transcript includes the learner text, cue and notes without a fabricated band', () => {
  const {c, rows} = make({parts: [2]});
  const draft = Flow.create(c, rows, sessionId);
  draft.answers.p2 = 'I learned to repair a bicycle.';
  draft.notes = 'tools; first repair; confidence';
  draft.elapsed = 91;
  const text = Flow.exportText(c, draft, rows);
  assert.match(text, /Time used: 1:31/);
  assert.match(text, /Describe a useful skill/);
  assert.match(text, /I learned to repair a bicycle/);
  assert.match(text, /Preparation notes:/);
  assert.doesNotMatch(text, /Band [0-9]|Pronunciation score/);
});
