/* Behaviour checks for playback lifecycle; no external DOM or TTS dependency.
   Run: node --test writing/tests_js/original_listening.test.cjs */
'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../static/writing/original-listening.js'), 'utf8');

class Events {
  constructor() { this.listeners = new Map(); }
  addEventListener(type, handler) {
    if (!this.listeners.has(type)) this.listeners.set(type, []);
    this.listeners.get(type).push(handler);
  }
  dispatchEvent(event) {
    (this.listeners.get(event.type) || []).forEach(handler => handler(event));
    return true;
  }
}
class Element extends Events {
  constructor(value = '') {
    super(); this.value = value; this.textContent = ''; this.disabled = false;
    this.options = []; this.dataset = {};
  }
  replaceChildren() { this.options = []; this.value = ''; }
  append(option) {
    this.options.push(option);
    if (this.options.length === 1) this.value = option.value;
  }
  click() { if (!this.disabled) this.dispatchEvent({ type: 'click' }); }
  change(value) { this.value = value; this.dispatchEvent({ type: 'change' }); }
}
const englishVoices = [
  {name: 'Alice', lang: 'en-GB', voiceURI: 'alice'},
  {name: 'Ben', lang: 'en-GB', voiceURI: 'ben'},
];
const defaultScripts = {
  '1': [{speaker:'Caller', text:'First sentence.'}, {speaker:'Adviser', text:'Second sentence.'}],
  '2': [{speaker:'Guide', text:'The second part.'}],
};
function setup({mode='practice', voices=englishVoices, scripts=defaultScripts, stored={}, autoStart=true} = {}) {
  const ids = ['listening-scripts','test-form','audio-play','audio-pause','audio-part',
    'audio-speed','audio-status','audio-speaker','voice-status','voice-one','voice-two','voice-preview'];
  const elements = Object.fromEntries(ids.map(id => [id, new Element()]));
  elements['listening-scripts'].textContent = JSON.stringify(scripts);
  elements['test-form'].dataset = {mode, audioKey:'audio-test'};
  elements['audio-part'].options = Object.keys(scripts).map(value => ({value}));
  elements['audio-part'].value = Object.keys(scripts)[0];
  elements['audio-speed'].value = '1';
  const storage = new Map(Object.entries(stored));
  const jobs = new Map(); let nextJob = 1;
  const window = new Events(); const speech = new Events();
  let installedVoices = voices;
  speech.paused = false; speech.current = null; speech.history = [];
  speech.getVoices = () => installedVoices;
  speech.speak = utterance => {
    speech.current = utterance; speech.history.push(utterance);
    if (autoStart && !speech.paused) utterance.onstart?.();
  };
  speech.pause = () => { speech.paused = true; };
  speech.resume = () => { speech.paused = false; };
  speech.cancel = () => {
    const previous = speech.current; speech.current = null;
    // In the Web Speech API, cancelling does not clear paused.
    previous?.onerror?.({error:'canceled'});
  };
  speech.finish = () => { const u = speech.current; speech.current = null; u?.onend?.(); };
  speech.error = error => { const u = speech.current; speech.current = null; u?.onerror?.({error}); };
  speech.install = values => { installedVoices = values; speech.dispatchEvent({type:'voiceschanged'}); };
  function Utterance(text) { this.text = text; }
  window.speechSynthesis = speech; window.SpeechSynthesisUtterance = Utterance;
  const context = {window, SpeechSynthesisUtterance:Utterance,
    Event:class { constructor(type) { this.type = type; } },
    document:{ getElementById:id => elements[id], createElement:() => new Element() },
    localStorage:{getItem:key => storage.get(key) || null, setItem:(key,value) => storage.set(key,value), removeItem:key => storage.delete(key)},
    setTimeout:(callback,delay) => { const id=nextJob++; jobs.set(id,{callback,delay}); return id; },
    clearTimeout:id => jobs.delete(id),
  };
  let starts = 0; window.addEventListener('ielts-listening-started', () => starts++);
  vm.runInNewContext(source, context);
  function runNextJob(expectedDelay) {
    assert.ok(jobs.size, 'expected a scheduled action');
    const [id, job] = jobs.entries().next().value;
    if (expectedDelay !== undefined) assert.equal(job.delay, expectedDelay);
    jobs.delete(id); job.callback();
  }
  return {elements, speech, jobs, storage, window, runNextJob, starts:() => starts};
}

test('late English voices enable playback and receive distinct default assignments', () => {
  const h = setup({voices:[]});
  assert.equal(h.elements['audio-play'].disabled, true);
  h.speech.install(englishVoices);
  assert.equal(h.elements['audio-play'].disabled, false);
  assert.equal(h.elements['voice-one'].value, 'alice');
  assert.equal(h.elements['voice-two'].value, 'ben');
});

test('a second voice arriving later replaces the automatic one-voice fallback', () => {
  const h = setup({voices:[englishVoices[0]]});
  assert.equal(h.elements['voice-two'].value, 'alice');
  h.speech.install(englishVoices);
  assert.equal(h.elements['voice-one'].value, 'alice');
  assert.equal(h.elements['voice-two'].value, 'ben');
});

test('voice refresh preserves explicit speaker choices', () => {
  const h = setup();
  h.elements['voice-one'].change('ben');
  h.elements['voice-two'].change('alice');
  h.speech.install([...englishVoices, {name:'Chris',lang:'en-US',voiceURI:'chris'}]);
  assert.equal(h.elements['voice-one'].value, 'ben');
  assert.equal(h.elements['voice-two'].value, 'alice');
});

test('preview speaks both chosen voices without starting the test or saving progress', () => {
  const h = setup({mode:'simulation'});
  h.elements['voice-preview'].click();
  assert.equal(h.speech.current.voice.voiceURI, 'alice');
  h.speech.finish();
  assert.equal(h.speech.current.voice.voiceURI, 'ben');
  h.speech.finish();
  assert.equal(h.starts(), 0);
  assert.equal(h.storage.has('audio-test'), false);
});

test('practice Pause then change part then Play clears native paused state', () => {
  const h = setup();
  h.elements['audio-play'].click();
  h.elements['audio-pause'].click();
  assert.equal(h.speech.paused, true);
  h.elements['audio-part'].change('2');
  h.elements['audio-play'].click();
  assert.equal(h.speech.paused, false);
  assert.equal(h.speech.current.text, 'The second part.');
  assert.match(h.elements['audio-status'].textContent, /Playing Part 2/);
});

for (const error of ['interrupted', 'canceled', 'network', 'not-allowed']) {
  test(`simulation can resume after current-token ${error} without skipping a sentence`, () => {
    const h = setup({mode:'simulation'});
    h.elements['audio-play'].click();
    const interrupted = h.speech.current;
    h.speech.error(error);
    assert.equal(h.elements['audio-play'].textContent, 'Resume audio');
    assert.equal(h.elements['voice-one'].disabled, false);
    interrupted.onend?.(); // A stale callback must not advance progress.
    h.elements['audio-play'].click();
    assert.equal(h.speech.current.text, 'First sentence.');
    assert.equal(JSON.parse(h.storage.get('audio-test')).cursor, 0);
  });
}

test('simulation does not start the countdown until an utterance starts successfully', () => {
  const h = setup({mode:'simulation', autoStart:false});
  h.elements['audio-play'].click();
  assert.equal(h.starts(), 0);
  h.speech.error('not-allowed');
  assert.equal(h.starts(), 0);
  h.elements['audio-play'].click();
  h.speech.current.onstart();
  assert.equal(h.starts(), 1);
});

test('two-person dialogue uses the two selected voices in turn', () => {
  const h = setup();
  h.elements['audio-play'].click();
  assert.equal(h.speech.current.voice.voiceURI, 'alice');
  h.speech.finish(); h.runNextJob(360);
  assert.equal(h.speech.current.voice.voiceURI, 'ben');
});

test('simulation runs selected parts once with the reading interval and no repeated Play restart', () => {
  const h = setup({mode:'simulation'});
  assert.equal(h.elements['audio-part'].disabled, true);
  assert.equal(h.elements['audio-pause'].disabled, true);
  h.elements['audio-play'].click();
  h.elements['audio-play'].click();
  assert.equal(h.speech.history.length, 1);
  h.speech.finish(); h.runNextJob(360);
  h.speech.finish(); h.runNextJob(80);
  assert.equal(h.elements['audio-part'].value, '2');
  h.elements['audio-play'].click();
  assert.equal(h.speech.history.length, 2);
  h.runNextJob(30000);
  assert.equal(h.speech.current.text, 'The second part.');
  h.speech.finish(); h.runNextJob(80);
  assert.equal(h.elements['audio-play'].disabled, true);
  assert.equal(h.elements['audio-play'].textContent, 'Audio complete');
  assert.deepEqual(JSON.parse(h.storage.get('audio-test')).completed, ['1','2']);
});

test('a restored simulation resumes at the saved sentence using the correct speaker', () => {
  const h = setup({mode:'simulation', stored:{'audio-test':JSON.stringify({part:'1',cursor:1,completed:[]})}});
  h.elements['audio-play'].click();
  assert.equal(h.speech.current.text, 'Second sentence.');
  assert.equal(h.speech.current.voice.voiceURI, 'ben');
});

test('restoring at the end of a part progresses without replaying its last sentence', () => {
  const h = setup({mode:'simulation', stored:{'audio-test':JSON.stringify({part:'1',cursor:2,completed:[]})}});
  h.elements['audio-play'].click();
  assert.equal(h.speech.history.length, 0);
  assert.equal(h.elements['audio-part'].value, '2');
  h.runNextJob(30000);
  assert.equal(h.speech.current.text, 'The second part.');
});

test('numeric decimal quantities remain together in speech chunks', () => {
  const h = setup({scripts:{'1':[{speaker:'Adviser',text:'The fee is 12.50 pounds. It starts at 9:30.'}]}});
  h.elements['audio-play'].click();
  assert.equal(h.speech.current.text, 'The fee is 12.50 pounds.');
});

test('submitting stops playback and clears simulation audio progress', () => {
  const h = setup({mode:'simulation'});
  h.elements['audio-play'].click();
  assert.equal(h.storage.has('audio-test'), true);
  h.elements['test-form'].dispatchEvent({type:'submit'});
  assert.equal(h.storage.has('audio-test'), false);
  assert.equal(h.speech.current, null);
  assert.equal(h.jobs.size, 0);
});
