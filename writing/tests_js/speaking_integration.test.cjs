/* Result playback integration: metadata must match the exact browser take.
   Run: node --test writing/tests_js/speaking_integration.test.cjs */
'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const resultSource = fs.readFileSync(path.join(__dirname, '../static/writing/speaking-results.js'), 'utf8');
const flush = async () => { for (let n = 0; n < 20; n++) await Promise.resolve(); };
const metadata = (questionKey, overrides = {}) => ({
  questionKey, saved: true, updatedAt: '2026-12-14T12:34:56.789Z',
  durationSeconds: 12.5, mimeType: 'audio/webm', size: 8, ...overrides,
});
const recording = (questionKey, overrides = {}) => ({
  ...metadata(questionKey), blob: new Blob(['my audio'], {type: 'audio/webm'}), ...overrides,
});

function resultPage(expected, available = {}, options = {}) {
  const calls = {created: [], lookedUp: [], urls: [], downloaded: [], microphone: 0};
  const cards = new Map();
  for (const key of options.cardKeys || expected.map(clip => clip.questionKey)) {
    const status = {textContent: ''};
    const player = {hidden: true, src: ''};
    const button = {hidden: true, listeners: {}, addEventListener(type, fn) { this.listeners[type] = fn; }};
    cards.set(key, {dataset: {recordingKey: key}, status, player, button,
      querySelector(selector) {
        if (selector === '[data-recording-status]') return status;
        if (selector === 'audio') return player;
        if (selector === '[data-recording-download]') return button;
        throw new Error('Unexpected result selector: ' + selector);
      }});
  }
  const config = {sessionKey: options.sessionKey ?? 'ielts-speaking-v2:7:1011:practice:1,3:solo:qa-result-session', clips: expected};
  const root = {
    document: {
      getElementById(id) { return id === 'speaking-recordings' ? {textContent: JSON.stringify(config)} : null; },
      querySelectorAll(selector) {
        assert.equal(selector, '[data-recording-key]');
        return [...cards.values()];
      },
    },
    IELTSSpeakingRecorder: {
      create(settings) {
        calls.created.push(settings.sessionKey);
        return {
          getClip(key) {
            calls.lookedUp.push(key);
            return options.readError ? Promise.reject(new Error('Storage unavailable')) : Promise.resolve(available[key] || null);
          },
          objectURL(key) { calls.urls.push(key); return Promise.resolve('blob:take-' + key); },
          download(key) { calls.downloaded.push(key); return Promise.resolve(true); },
          start() { calls.microphone++; throw new Error('Review must never open a microphone'); },
          testMicrophone() { calls.microphone++; throw new Error('Review must never request a sound check'); },
        };
      },
    },
  };
  vm.runInNewContext(resultSource, {window: root});
  return {calls, cards, root, config};
}

test('result restores exact per-question takes in the server-derived sitting scope without microphone access', async () => {
  const page = resultPage([metadata('p1-0'), metadata('p3-1')], {
    'p1-0': recording('p1-0'), 'p3-1': recording('p3-1'),
  }, {cardKeys: ['p1-0', 'p1-1', 'p3-1']});
  await flush();
  assert.deepEqual(page.calls.created, [page.config.sessionKey]);
  assert.deepEqual(page.calls.lookedUp, ['p1-0', 'p3-1']);
  assert.deepEqual(page.calls.urls, ['p1-0', 'p3-1']);
  assert.equal(page.cards.get('p1-0').player.src, 'blob:take-p1-0');
  assert.equal(page.cards.get('p3-1').player.src, 'blob:take-p3-1');
  assert.equal(page.cards.get('p1-1').player.hidden, true);
  assert.equal(page.calls.microphone, 0);
  page.cards.get('p3-1').button.listeners.click();
  assert.deepEqual(page.calls.downloaded, ['p3-1']);
});

test('an unsaved replacement never substitutes the older persisted take', async () => {
  const page = resultPage([metadata('p1-0', {saved: false})], {'p1-0': recording('p1-0')});
  await flush();
  assert.deepEqual(page.calls.lookedUp, []);
  assert.deepEqual(page.calls.urls, []);
  assert.equal(page.cards.get('p1-0').player.hidden, true);
  assert.match(page.cards.get('p1-0').status.textContent, /not saved/);
});

test('wrong take, wrong question, size mismatch and missing audio remain unavailable', async t => {
  const cases = {
    'older take': recording('p1-0', {updatedAt: '2026-12-13T12:34:56.789Z'}),
    'wrong question': recording('p3-0'),
    'different size': recording('p1-0', {size: 4}),
    'uncommitted clip': recording('p1-0', {saved: false}),
    'missing bytes': recording('p1-0', {blob: null}),
    'different device': null,
  };
  for (const [name, actual] of Object.entries(cases)) {
    await t.test(name, async () => {
      const page = resultPage([metadata('p1-0')], {'p1-0': actual});
      await flush();
      assert.deepEqual(page.calls.urls, []);
      assert.equal(page.cards.get('p1-0').player.hidden, true);
      assert.equal(page.cards.get('p1-0').button.hidden, true);
      assert.match(page.cards.get('p1-0').status.textContent, /unavailable/);
    });
  }
});

test('a browser storage failure preserves a readable result without audio or capture', async () => {
  const page = resultPage([metadata('p1-0')], {}, {readError: true});
  await flush();
  assert.match(page.cards.get('p1-0').status.textContent, /saved transcript is still available/);
  assert.equal(page.cards.get('p1-0').player.hidden, true);
  assert.equal(page.calls.microphone, 0);
});

test('legacy results without a sitting scope do not search another recording store', async () => {
  const page = resultPage([metadata('p1-0')], {'p1-0': recording('p1-0')}, {sessionKey: ''});
  await flush();
  assert.deepEqual(page.calls.created, []);
  assert.deepEqual(page.calls.lookedUp, []);
});

test('metadata without a corresponding displayed question is never used for playback', async () => {
  const page = resultPage([metadata('p1-0'), metadata('p3-0')], {
    'p1-0': recording('p1-0'), 'p3-0': recording('p3-0'),
  }, {cardKeys: ['p1-0']});
  await flush();
  assert.deepEqual(page.calls.lookedUp, ['p1-0']);
  assert.deepEqual(page.calls.urls, ['p1-0']);
});

// Event-driven DOM/media doubles execute the real controller, without opening
// a browser or microphone. The template supplies its actual control IDs.
const Flow = require('../static/writing/speaking-flow.js');
const controllerSource = fs.readFileSync(path.join(__dirname, '../static/writing/speaking-studio.js'), 'utf8');
const roomTemplate = fs.readFileSync(path.join(__dirname, '../templates/writing/speaking.html'), 'utf8');

async function speakingRoom(options = {}) {
  const config = {
    testId: 1011, title: 'Original speaking rehearsal', userKey: '7', mode: 'practice',
    parts: [1], part1: ['What do you enjoy about your neighbourhood?', 'How has it changed recently?'],
    part2: {topic: 'Describe a skill you learned.', bullets: ['what it was', 'who helped you'], closing: 'Explain why it was useful.'},
    part3: ['Why do adults continue learning?'], durationSeconds: 0, fullId: null, fresh: false,
    sessionKey: 'ielts-speaking-v2:7:1011:practice:1:solo', ...options.config,
  };
  const log = [], errors = [], nodes = [], byID = new Map(), timers = new Map(), intervals = new Map();
  const storage = new Map();
  if (options.draft) storage.set(config.sessionKey, JSON.stringify(options.draft));
  let now = 0, timerID = 0, uuidID = 0, submitted = 0, latestRecorderSettings = null;
  const calls = {checks: 0, started: [], stopped: [], created: [], released: 0, audioDuringPrompt: false};
  class Events {
    constructor() { this.listeners = new Map(); }
    addEventListener(type, fn) {
      if (!this.listeners.has(type)) this.listeners.set(type, []);
      this.listeners.get(type).push(fn);
    }
    removeEventListener(type, fn) { this.listeners.set(type, (this.listeners.get(type) || []).filter(item => item !== fn)); }
    fire(type, extra = {}) {
      const event = {type, target: this, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }, ...extra};
      for (const listener of this.listeners.get(type) || []) {
        try {
          const result = listener(event);
          if (result && typeof result.catch === 'function') result.catch(error => errors.push(error));
        } catch (error) { errors.push(error); }
      }
      return event;
    }
  }
  class Element extends Events {
    constructor(tagName = 'div') {
      super(); this.tagName = tagName.toUpperCase(); this.children = []; this.dataset = {};
      this.style = {}; this.attributes = {}; this.textContent = ''; this.value = ''; this.checked = false;
      this.hidden = false; this.disabled = false; this.parentElement = null; this.paused = true;
      const classes = new Set();
      this.classList = {
        toggle(name, force) { const present = force ?? !classes.has(name); present ? classes.add(name) : classes.delete(name); return present; },
        add(name) { classes.add(name); }, remove(name) { classes.delete(name); }, contains(name) { return classes.has(name); },
      };
      nodes.push(this);
    }
    append(...children) { for (const child of children) { child.parentElement = this; this.children.push(child); } }
    appendChild(child) { this.append(child); return child; }
    replaceChildren(...children) { this.children = []; this.append(...children); }
    setAttribute(name, value) { this.attributes[name] = String(value); }
    getAttribute(name) { return this.attributes[name] ?? null; }
    querySelector(selector) {
      if (selector === 'span') {
        if (!this.children.length) this.append(new Element('span'));
        return this.children[0];
      }
      return this.querySelectorAll(selector)[0] || null;
    }
    querySelectorAll(selector) { return nodes.filter(node => node.tagName === selector.toUpperCase()); }
    focus() { this.focused = true; }
    pause() { this.paused = true; }
    play() { this.paused = false; return Promise.resolve(); }
    click() { if (!this.disabled) this.fire('click'); }
    remove() { if (this.parentElement) this.parentElement.children = this.parentElement.children.filter(node => node !== this); }
    submit() { submitted++; }
  }
  for (const match of roomTemplate.matchAll(/<([a-z][a-z0-9]*)\b([^>]*\bid="([^"]+)"[^>]*)>/g)) {
    if (match[3].includes('{{')) continue;
    const node = new Element(match[1]); node.id = match[3];
    node.hidden = /\bhidden\b/.test(match[2]); node.checked = /\bchecked\b/.test(match[2]);
    node.value = /\bvalue="([^"]*)"/.exec(match[2])?.[1] || '';
    node.name = /\bname="([^"]*)"/.exec(match[2])?.[1] || '';
    byID.set(node.id, node);
  }
  const source = new Element('script'); source.textContent = JSON.stringify(config); byID.set('speaking-config', source);
  byID.get('speaking-clock').parentElement = new Element('span');
  const document = new Events(); document.hidden = false; document.body = new Element('body');
  document.getElementById = id => byID.get(id) || null;
  document.createElement = tag => new Element(tag);
  document.querySelectorAll = selector => nodes.filter(node => node.tagName === selector.toUpperCase());
  const root = new Events(); root.document = document; root.IELTSSpeakingFlow = Flow;
  root.crypto = {randomUUID: () => '00000000-0000-4000-8000-' + String(++uuidID).padStart(12, '0')};
  root.confirm = () => options.confirmNew !== false;
  root.location = {reload() { log.push('reload'); }};
  const synth = new Events(); synth.paused = false; synth.speaking = false; synth.active = null;
  synth.getVoices = () => options.voice ? [{name: 'English voice', voiceURI: 'english', lang: 'en-GB'}] : [];
  synth.cancel = () => { synth.speaking = false; synth.active = null; log.push('cancel-speech'); };
  synth.resume = () => { synth.paused = false; };
  synth.speak = utterance => { synth.speaking = true; synth.active = utterance; log.push('prompt:' + utterance.text); utterance.onstart?.(); };
  synth.end = () => { const utterance = synth.active; synth.active = null; synth.speaking = false; utterance?.onend?.(); };
  root.speechSynthesis = synth;
  root.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  const clips = new Map(Object.entries(options.clips || {}));
  root.IELTSSpeakingRecorder = {create(settings) {
    calls.created.push(settings.sessionKey);
    latestRecorderSettings = settings;
    let active = null;
    const recorder = {
      state: 'idle',
      supported: () => ({recording: options.supported !== false, transcription: false, storage: true, levels: options.levels === true}),
      loadClips: () => Promise.resolve([...clips.values()]),
      testMicrophone() {
        calls.checks++; log.push('microphone-check');
        if (options.checkError) return Promise.reject(new Error('Microphone denied'));
        if (options.levels) {
          const started = now; recorder.state = 'testing'; settings.onState?.({state: 'testing'});
          for (let offset = 0; offset < 3000; offset += 200) {
            now = started + offset;
            settings.onLevel?.(offset < 1000 ? 0.005 : 0.18);
          }
          now = started + 3000; recorder.state = 'idle';
        }
        return Promise.resolve({working: true, blob: new Blob(['sample']), durationSeconds: 3});
      },
      start(key) {
        calls.started.push(key); log.push('record:' + key);
        if (synth.speaking) calls.audioDuringPrompt = true;
        if (options.startError) return Promise.reject(new Error('Permission changed'));
        recorder.state = 'recording'; active = key;
        settings.onState?.({state: 'recording'});
        return Promise.resolve({questionKey: key});
      },
      stop() {
        if (!active) return Promise.resolve(null);
        const key = active; active = null; recorder.state = 'idle';
        calls.stopped.push(key); log.push('stop:' + key);
        const clip = recording(key); clips.set(key, clip); settings.onClip?.(clip);
        return Promise.resolve(clip);
      },
      objectURL: key => Promise.resolve(clips.has(key) ? 'blob:take-' + key : null),
      download: () => Promise.resolve(true),
      release() { calls.released++; return recorder.stop(); },
    };
    return recorder;
  }};
  const localStorage = {getItem: key => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, String(value)), removeItem: key => storage.delete(key)};
  const setTimeout = (fn, ms) => { const id = ++timerID; timers.set(id, {fn, at: now + ms}); return id; };
  const clearTimeout = id => timers.delete(id);
  const setInterval = fn => { const id = ++timerID; intervals.set(id, fn); return id; };
  const clearInterval = id => intervals.delete(id);
  const URL = {createObjectURL: () => 'blob:room-audio', revokeObjectURL() {}};
  Object.assign(root, {localStorage, setTimeout, clearTimeout, setInterval, clearInterval, URL});
  class ClockDate extends Date { static now() { return now; } }
  vm.runInNewContext(controllerSource, {window: root, document, localStorage, Date: ClockDate,
    setTimeout, clearTimeout, setInterval, clearInterval, URL, Blob,
    SpeechSynthesisUtterance: root.SpeechSynthesisUtterance});
  await flush();
  function checkErrors() { if (errors.length) throw errors.shift(); }
  checkErrors();
  return {
    config, calls, log, nodes, storage, root, document, synth,
    element: id => byID.get(id.startsWith('speaking-') || id === 'time-used' ? id : 'speaking-' + id),
    draft: () => JSON.parse(storage.get(config.sessionKey) || 'null'),
    submissions: () => submitted,
    async click(id) { this.element(id).click(); await flush(); checkErrors(); },
    async type(id, value) { const field = this.element(id); field.value = value; field.fire('input'); await flush(); checkErrors(); },
    async chooseTyped() { const field = this.element('typed'); field.checked = true; field.fire('change'); await flush(); checkErrors(); },
    async advance(ms) {
      now += ms;
      for (const [id, timer] of [...timers]) if (timer.at <= now) { timers.delete(id); timer.fn(); }
      for (const callback of intervals.values()) callback();
      await flush(); checkErrors();
    },
    async level(value, ms = 100) {
      now += ms; latestRecorderSettings?.onLevel?.(value);
      for (const callback of intervals.values()) callback();
      await flush(); checkErrors();
    },
    async finishPrompt() {
      for (let n = 0; synth.active && n < 20; n++) { synth.end(); await flush(); }
      checkErrors();
    },
    async fire(target, type, event = {}) { const result = target.fire(type, event); await flush(); checkErrors(); return result; },
  };
}

test('room waits for explicit begin and ends examiner speech before opening answer capture', async () => {
  const room = await speakingRoom({voice: true});
  await room.advance(10000);
  assert.equal(room.calls.checks, 0);
  assert.deepEqual(room.calls.started, []);
  await room.click('begin');
  assert.equal(room.calls.checks, 1);
  assert.equal(room.synth.speaking, true);
  assert.deepEqual(room.calls.started, []);
  await room.finishPrompt();
  assert.deepEqual(room.calls.started, ['p1-0']);
  assert.equal(room.calls.audioDuringPrompt, false);
  await room.click('primary');
  assert.deepEqual(room.calls.stopped, ['p1-0']);
  assert.equal(room.synth.speaking, true);
  assert.equal(room.calls.started.length, 1);
  await room.finishPrompt();
  assert.deepEqual(room.calls.started, ['p1-0', 'p1-1']);
  assert.equal(room.calls.audioDuringPrompt, false);
  assert.ok(room.log.indexOf('stop:p1-0') < room.log.findIndex(entry => entry.includes('How has it changed')));
});

test('microphone check denial leaves setup usable and typed practice can continue', async () => {
  const room = await speakingRoom({checkError: true});
  await room.click('begin');
  assert.equal(room.element('setup').hidden, false);
  assert.equal(room.element('begin').disabled, false);
  assert.deepEqual(room.calls.started, []);
  await room.chooseTyped();
  await room.click('begin');
  assert.equal(room.element('session').hidden, false);
  assert.equal(room.draft().phase, 'response');
  assert.equal(room.draft().typed, true);
});

test('permission loss at answer start offers a visible typed fallback and recovers', async () => {
  const room = await speakingRoom({startError: true});
  await room.click('begin');
  assert.equal(room.element('phase-label').textContent, 'Paused');
  assert.equal(room.element('use-typed').hidden, false);
  assert.equal(room.element('primary').disabled, false);
  await room.click('use-typed');
  assert.equal(room.draft().phase, 'response');
  assert.equal(room.draft().typed, true);
  assert.equal(room.element('answer').readOnly, false);
});

test('cancelled navigation keeps the live answer clock running', async () => {
  const room = await speakingRoom();
  await room.click('begin');
  await room.advance(6000);
  const before = room.draft().elapsed;
  const event = await room.fire(room.root, 'beforeunload');
  assert.equal(event.defaultPrevented, true);
  // No pagehide follows: the learner chose to remain in the room.
  await room.advance(6000);
  assert.ok(room.draft().elapsed >= before + 6);
  assert.equal(room.draft().phase, 'response');
  assert.deepEqual(room.calls.stopped, []);
});

test('Part 2 preparation and response expire into review with the typed answer intact', async () => {
  const room = await speakingRoom({config: {parts: [2], sessionKey: 'ielts-speaking-v2:7:1011:practice:2:solo'}});
  await room.chooseTyped();
  await room.click('begin');
  assert.equal(room.draft().phase, 'preparation');
  assert.equal(room.draft().phaseRemaining, 60);
  await room.advance(60000);
  assert.equal(room.draft().phase, 'response');
  assert.equal(room.draft().phaseRemaining, 120);
  await room.type('answer', 'I learned to repair my bicycle with a friend.');
  await room.advance(120000);
  assert.equal(room.element('review').hidden, false);
  assert.equal(room.draft().phase, 'review');
  assert.equal(room.draft().answers.p2, 'I learned to repair my bicycle with a friend.');
  assert.deepEqual(room.draft().completed, ['p2']);
});

test('paused preparation restores its remaining time only after explicit resume', async () => {
  const base = {testId: 1011, mode: 'practice', parts: [2], part1: [], part2: {topic: 'A skill'}, part3: [], durationSeconds: 0};
  const draft = Flow.create(base, Flow.questions(base), 'qa-resumable-draft');
  Object.assign(draft, {phase: 'paused', resumePhase: 'preparation', phaseRemaining: 37, phaseElapsed: 23, elapsed: 23, typed: true, notes: 'sequence and reason'});
  const room = await speakingRoom({draft, config: {parts: [2]}});
  await room.advance(20000);
  assert.equal(room.calls.checks, 0);
  assert.deepEqual(room.calls.started, []);
  assert.equal(room.element('resume').hidden, false);
  await room.click('resume-button');
  assert.equal(room.draft().phase, 'preparation');
  assert.equal(room.draft().phaseRemaining, 37);
  assert.equal(room.draft().notes, 'sequence and reason');
  await room.advance(37000);
  assert.equal(room.draft().phase, 'response');
});

test('reviewing a saved audio sitting never requires permission or starts recording', async () => {
  const base = {testId: 1011, mode: 'practice', parts: [1], part1: ['One question'], part3: [], durationSeconds: 0};
  const draft = Flow.create(base, Flow.questions(base), 'qa-reviewed-draft');
  Object.assign(draft, {phase: 'submitted', completed: ['p1-0'], answers: {'p1-0': 'Saved answer.'}, typed: false});
  const room = await speakingRoom({draft, config: {part1: ['One question']}, clips: {'p1-0': recording('p1-0')}});
  await room.click('resume-button');
  assert.equal(room.element('review').hidden, false);
  assert.equal(room.calls.checks, 0);
  assert.deepEqual(room.calls.started, []);
});

test('review submission sends the original question slots, notes and sitting identity once', async () => {
  const room = await speakingRoom({config: {parts: [3], part3: ['Why learn?', 'What helps learning?']}});
  await room.chooseTyped();
  await room.click('begin');
  await room.type('notes', 'Two reasons and an example.');
  await room.type('answer', 'Learning broadens our choices.');
  await room.click('primary');
  await room.type('answer', 'Regular practice helps.');
  await room.click('primary');
  assert.equal(room.draft().phase, 'review');
  await room.fire(room.element('form'), 'submit');
  const fields = room.element('answer-fields').children;
  assert.deepEqual(fields.filter(node => node.name === 'part1_answer').map(node => node.value), ['', '']);
  assert.deepEqual(fields.filter(node => node.name === 'part3_answer').map(node => node.value), ['Learning broadens our choices.', 'Regular practice helps.']);
  assert.equal(room.element('notes-field').value, 'Two reasons and an example.');
  assert.equal(room.element('session-id').value, room.draft().sessionId);
  assert.equal(room.element('parts-field').value, '3');
  assert.equal(room.submissions(), 1);
  await room.fire(room.element('form'), 'submit');
  assert.equal(room.submissions(), 1);
});

test('calibrated hands-free waits for speech before silence can advance to the next question', async () => {
  const room = await speakingRoom({voice: true, levels: true});
  assert.equal(room.element('hands-free').checked, false);
  assert.equal(room.element('hands-free').disabled, false);
  await room.click('voice-preview');
  await room.finishPrompt();
  room.element('sound-confirm').checked = true;
  room.element('hands-free').checked = true;
  room.element('silence').value = '5';
  await room.click('begin');
  await room.finishPrompt();
  assert.equal(room.draft().handsFree, true);
  assert.equal(room.draft().phase, 'response');
  for (let n = 0; n < 8; n++) await room.level(0.001, 1000);
  assert.deepEqual(room.calls.stopped, []);
  assert.deepEqual(room.calls.started, ['p1-0']);
  assert.match(room.element('voice-activity').textContent, /initial pause does not advance/);
  for (let n = 0; n < 8; n++) await room.level(0.2, 100);
  for (let n = 0; n < 4; n++) await room.level(0.001, 1000);
  assert.deepEqual(room.calls.stopped, []);
  await room.level(0.001, 1100);
  assert.deepEqual(room.calls.stopped, ['p1-0']);
  assert.equal(room.draft().current, 1);
  assert.equal(room.synth.speaking, true);
  await room.finishPrompt();
  assert.deepEqual(room.calls.started, ['p1-0', 'p1-1']);
  assert.equal(room.calls.audioDuringPrompt, false);
});

test('without AudioContext levels the room keeps manual recording controls usable', async () => {
  const room = await speakingRoom({levels: false});
  assert.equal(room.element('hands-free').disabled, true);
  assert.match(room.element('hands-free-note').textContent, /Finish answer/);
  await room.click('begin');
  assert.equal(room.draft().handsFree, false);
  assert.equal(room.draft().phase, 'response');
  await room.advance(10000);
  assert.deepEqual(room.calls.stopped, []);
  await room.click('primary');
  assert.deepEqual(room.calls.stopped, ['p1-0']);
  assert.deepEqual(room.calls.started, ['p1-0', 'p1-1']);
});
