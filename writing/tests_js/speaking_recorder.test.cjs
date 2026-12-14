/* Recording lifecycle regression checks with event-driven browser doubles.
   Run: node --test writing/tests_js/speaking_recorder.test.cjs */
'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../static/writing/speaking-recorder.js'), 'utf8');
const flush = async () => { for (let i = 0; i < 16; i++) await Promise.resolve(); };

class Events {
  constructor() { this.listeners = new Map(); }
  addEventListener(type, callback) { if (!this.listeners.has(type)) this.listeners.set(type, new Set()); this.listeners.get(type).add(callback); }
  removeEventListener(type, callback) { this.listeners.get(type)?.delete(callback); }
  dispatch(type, value = {}) { this['on' + type]?.(value); this.listeners.get(type)?.forEach(callback => callback(value)); }
}
class Track extends Events {
  constructor() { super(); this.stopCalls = 0; this.readyState = 'live'; }
  stop() { this.stopCalls++; this.readyState = 'ended'; }
  unplug() { this.readyState = 'ended'; this.dispatch('ended'); }
}
const makeStream = () => { const track = new Track(); return {track, getTracks: () => [track]}; };

function harness(settings = {}) {
  const options = {bytes: 'audio-data', supportedTypes: ['audio/webm;codecs=opus'], ...settings};
  let time = 0, timerID = 0, urlID = 0;
  const timers = new Map(), streams = [], captures = [], recognitions = [], contexts = [];
  const database = new Map(), urlBlobs = new Map(), revoked = [], downloads = [];
  const events = {states: [], transcripts: [], clips: [], errors: [], levels: []};
  const window = new Events();
  let mediaRequests = 0, storageWrites = 0;
  window.setTimeout = (callback, delay) => { const id = ++timerID; timers.set(id, {callback, at: time + delay}); return id; };
  window.clearTimeout = id => timers.delete(id);
  window.performance = {now: () => time};
  window.Blob = Blob;
  window.URL = {
    createObjectURL: blob => { const url = 'blob:test-' + (++urlID); urlBlobs.set(url, blob); return url; },
    revokeObjectURL: url => { revoked.push(url); urlBlobs.delete(url); },
  };
  window.document = {
    body: {appendChild() {}},
    createElement: () => ({click() { downloads.push({name: this.download, url: this.href}); }, remove() {}}),
  };
  window.navigator = {mediaDevices: {getUserMedia() {
    mediaRequests++;
    if (options.getUserMedia) return options.getUserMedia();
    if (options.permissionError) return Promise.reject(options.permissionError);
    const stream = makeStream(); streams.push(stream); return Promise.resolve(stream);
  }}};
  class Recorder extends Events {
    static isTypeSupported(type) { return options.supportedTypes.includes(type); }
    constructor(stream, config = {}) {
      super(); this.stream = stream; this.config = config; this.state = 'inactive'; this.stopCalls = 0;
      this.mimeType = config.mimeType || 'audio/webm'; captures.push(this);
    }
    start() { this.state = 'recording'; if (!options.manualRecorderStart) queueMicrotask(() => this.dispatch('start')); }
    stop() {
      if (this.state === 'inactive') throw new Error('inactive');
      this.stopCalls++; this.state = 'inactive';
      const bytes = options.bytes;
      queueMicrotask(() => {
        this.dispatch('dataavailable', {data: new Blob([bytes], {type: this.mimeType})});
        this.dispatch('stop');
      });
    }
  }
  window.MediaRecorder = settings.unsupported ? undefined : Recorder;
  class Recognition extends Events {
    constructor() { super(); this.stopCalls = 0; this.abortCalls = 0; recognitions.push(this); }
    start() { queueMicrotask(() => this.dispatch('start')); }
    stop() { this.stopCalls++; if (!options.manualRecognitionStop) queueMicrotask(() => this.dispatch('end')); }
    abort() { this.abortCalls++; this.dispatch('end'); }
    result(items, resultIndex = 0) {
      const results = items.map(item => { const row = [{transcript: item.text}]; row.isFinal = item.final; return row; });
      this.dispatch('result', {results, resultIndex});
    }
  }
  window.SpeechRecognition = options.noRecognition ? undefined : Recognition;
  if (options.levels) {
    window.AudioContext = class {
      constructor() { this.state = 'running'; this.closed = false; contexts.push(this); }
      createAnalyser() { return {fftSize: 512, getByteTimeDomainData: array => array.fill(140), disconnect() {}}; }
      createMediaStreamSource() { return {connect() {}, disconnect() {}}; }
      close() { this.closed = true; return Promise.resolve(); }
    };
    window.requestAnimationFrame = callback => window.setTimeout(() => callback(time), 16);
    window.cancelAnimationFrame = window.clearTimeout;
  }
  const db = {
    objectStoreNames: {contains: () => true},
    close() {},
    transaction() {
      const tx = {};
      function request(value, mutation) {
        const req = {};
        queueMicrotask(() => {
          req.result = value; req.onsuccess?.();
          queueMicrotask(() => {
            if (mutation && options.quotaError) {
              tx.error = Object.assign(new Error('quota'), {name: 'QuotaExceededError'}); tx.onabort?.();
            } else { mutation?.(); tx.oncomplete?.(); }
          });
        });
        return req;
      }
      tx.objectStore = () => ({
        put: record => { storageWrites++; return request(record.id, () => database.set(record.id, {...record})); },
        get: id => request(database.get(id)),
        delete: id => request(undefined, () => database.delete(id)),
        index: () => ({getAll: sessionKey => request([...database.values()].filter(record => record.sessionKey === sessionKey))}),
      });
      return tx;
    },
  };
  window.indexedDB = options.noStorage ? undefined : {open() {
    const req = {};
    queueMicrotask(() => { req.result = db; req.onsuccess?.(); });
    return req;
  }};
  vm.runInNewContext(source, {window, Blob, Date, Map, Uint8Array, Promise});
  function create(sessionKey = 'user1:test1011:session-a') {
    return window.IELTSSpeakingRecorder.create({
      sessionKey,
      onState: event => events.states.push(event),
      onTranscript: event => events.transcripts.push(event),
      onClip: event => events.clips.push(event),
      onError: event => events.errors.push(event),
      onLevel: value => events.levels.push(value),
    });
  }
  async function advance(milliseconds) {
    const end = time + milliseconds;
    for (;;) {
      const entry = [...timers].filter(([, job]) => job.at <= end).sort((a, b) => a[1].at - b[1].at)[0];
      if (!entry) break;
      timers.delete(entry[0]); time = entry[1].at; entry[1].callback(); await flush();
    }
    time = end; await flush();
  }
  return {window, options, create, events, streams, captures, recognitions, contexts, database, revoked, downloads,
    advance, mediaRequests: () => mediaRequests, storageWrites: () => storageWrites};
}

test('loading a recording collection never activates the microphone or recognition', async () => {
  const h = harness(); const recorder = h.create();
  assert.equal((await recorder.loadClips()).length, 0);
  assert.equal(h.mediaRequests(), 0); assert.equal(h.recognitions.length, 0);
  assert.equal(recorder.supported().recording, true);
});

test('permission denial rejects start without stranding the requesting state', async () => {
  const h = harness({permissionError: Object.assign(new Error('denied'), {name: 'NotAllowedError'})});
  const recorder = h.create();
  await assert.rejects(recorder.start('p1-0'), /denied/);
  assert.equal(recorder.state, 'idle'); assert.equal(h.captures.length, 0);
  assert.equal(h.events.errors[0].code, 'microphone-denied');
});

test('stop cancels a pending permission request and closes any late stream', async () => {
  let allow;
  const h = harness({getUserMedia: () => new Promise(resolve => { allow = resolve; })});
  const recorder = h.create(); const started = recorder.start('p1-0'); await flush();
  assert.equal(await recorder.stop(), null); assert.equal(await started, null);
  const stream = makeStream(); allow(stream); await flush();
  assert.equal(stream.track.readyState, 'ended'); assert.equal(h.captures.length, 0);
  assert.equal(recorder.state, 'idle');
});

test('a second start cannot reactivate an older pending microphone request', async () => {
  const pending = [];
  const h = harness({getUserMedia: () => new Promise(resolve => pending.push(resolve))});
  const recorder = h.create(); const first = recorder.start('p1-0'); await flush();
  const second = recorder.start('p1-1'); await flush();
  assert.equal(await first, null);
  const oldStream = makeStream(), newStream = makeStream(); pending[0](oldStream); pending[1](newStream);
  assert.equal((await second).questionKey, 'p1-1');
  assert.equal(oldStream.track.readyState, 'ended'); assert.equal(h.captures.length, 1);
  await recorder.stop(); assert.equal(newStream.track.readyState, 'ended');
  assert.equal(h.events.clips[0].questionKey, 'p1-1');
});

test('release during pending permission keeps the session closed after resolution', async () => {
  let allow;
  const h = harness({getUserMedia: () => new Promise(resolve => { allow = resolve; })});
  const recorder = h.create(); const starting = recorder.start('p1-0'); await flush();
  await recorder.release(); assert.equal(await starting, null);
  const stream = makeStream(); allow(stream); await flush();
  assert.equal(stream.track.readyState, 'ended'); assert.equal(recorder.state, 'closed');
  await assert.rejects(recorder.start('p1-1'), /closed/);
});

test('supported MIME negotiation and downloads use the actual recorded format', async () => {
  const h = harness({supportedTypes: ['audio/mp4']}); const recorder = h.create();
  await recorder.start('p1-0'); await h.advance(500); const clip = await recorder.stop();
  assert.equal(h.captures[0].config.mimeType, 'audio/mp4'); assert.equal(clip.mimeType, 'audio/mp4');
  assert.equal(await recorder.download('p1-0', 'my answer.webm'), true);
  assert.equal(h.downloads[0].name, 'my-answer.m4a');
  await h.advance(2000); assert.ok(h.revoked.includes(h.downloads[0].url));
});

test('stop waits for final audio and final recognition words without duplicating results', async () => {
  const h = harness({manualRecognitionStop: true}); const recorder = h.create();
  await recorder.start('p2', {transcription: true}); const recognition = h.recognitions[0];
  recognition.result([{text: 'Hello', final: true}]);
  recognition.result([{text: 'Hello', final: true}]);
  recognition.result([{text: 'Hello', final: true}, {text: 'world', final: false}], 1);
  await h.advance(2500);
  let settled = false; const stopping = recorder.stop().then(clip => { settled = true; return clip; });
  await flush(); assert.equal(settled, false); assert.equal(h.events.clips.length, 0);
  recognition.result([{text: 'Hello', final: true}, {text: 'world', final: true}], 1);
  recognition.dispatch('end'); const clip = await stopping;
  assert.equal(clip.finalText, 'Hello world'); assert.equal(clip.durationSeconds, 2.5);
  assert.equal(clip.saved, true); assert.equal(h.events.clips.length, 1);
  assert.equal(h.streams[0].track.readyState, 'ended');
  const reloaded = h.create(); assert.equal((await reloaded.getClip('p2')).finalText, 'Hello world');
});

test('a recogniser that never ends cannot block saving and navigation indefinitely', async () => {
  const h = harness({manualRecognitionStop: true}); const recorder = h.create();
  await recorder.start('p2', {transcription: true});
  h.recognitions[0].result([{text: 'A final answer', final: true}]);
  const stopping = recorder.stop(); await flush(); await h.advance(1500);
  const clip = await stopping;
  assert.equal(clip.finalText, 'A final answer'); assert.equal(h.recognitions[0].abortCalls, 1);
  assert.equal(recorder.state, 'idle');
});

test('rerecording keeps the old clip until a nonempty replacement is ready', async () => {
  const h = harness(); const recorder = h.create();
  await recorder.start('p1-0'); const original = await recorder.stop();
  const oldURL = await recorder.objectURL('p1-0');
  h.options.bytes = ''; await recorder.start('p1-0'); assert.equal(await recorder.stop(), null);
  assert.equal((await recorder.getClip('p1-0')).blob, original.blob);
  assert.equal(await recorder.objectURL('p1-0'), oldURL); assert.equal(h.revoked.includes(oldURL), false);
  h.options.bytes = 'replacement'; await recorder.start('p1-0'); const replacement = await recorder.stop();
  assert.notEqual(replacement.blob, original.blob); assert.equal(h.revoked.includes(oldURL), true);
  assert.equal(h.database.size, 1); assert.equal((await recorder.loadClips()).length, 1);
});

test('an aborted storage transaction remains playable but is never labelled saved', async () => {
  const h = harness(); const recorder = h.create();
  await recorder.start('p1-0'); const first = await recorder.stop();
  h.options.quotaError = true; h.options.bytes = 'new unsaved recording';
  await recorder.start('p1-0'); const second = await recorder.stop();
  assert.equal(second.saved, false); assert.equal(await recorder.download('p1-0'), true);
  assert.ok(h.events.errors.some(error => error.code === 'storage-unavailable'));
  const reloaded = h.create(); const durable = await reloaded.getClip('p1-0');
  assert.equal(durable.size, first.size); assert.equal(durable.saved, true);
});

test('stored recordings are isolated by the exact user and session scope', async () => {
  const h = harness(); const first = h.create('user1:session-a');
  await first.start('p1-0'); await first.stop();
  const otherUser = h.create('user2:session-a'); const otherSession = h.create('user1:session-b');
  assert.equal((await otherUser.loadClips()).length, 0); assert.equal(await otherUser.getClip('p1-0'), null);
  assert.equal((await otherSession.loadClips()).length, 0); assert.equal(await otherSession.getClip('p1-0'), null);
  assert.equal((await h.create('user1:session-a').loadClips()).length, 1);
});

test('microphone disconnection finalises captured audio and releases resources', async () => {
  const h = harness({levels: true}); const recorder = h.create();
  await recorder.start('p1-0'); await h.advance(100); h.streams[0].track.unplug(); await flush();
  assert.equal(h.events.clips.length, 1); assert.equal(recorder.state, 'idle');
  assert.ok(h.events.errors.some(error => error.code === 'microphone-disconnected'));
  assert.ok(h.contexts.every(context => context.closed));
});

test('recognition restart retains earlier final words exactly once', async () => {
  const h = harness(); const recorder = h.create();
  await recorder.start('p2', {transcription: true});
  h.recognitions[0].result([{text: 'The first idea.', final: true}]); h.recognitions[0].dispatch('end');
  await h.advance(250); assert.equal(h.recognitions.length, 2);
  h.recognitions[1].result([{text: 'The next idea.', final: true}]);
  const clip = await recorder.stop(); assert.equal(clip.finalText, 'The first idea. The next idea.');
});

test('microphone preflight returns playable audio but never creates an answer recording', async () => {
  const h = harness({levels: true}); const recorder = h.create();
  const checking = recorder.testMicrophone(); await flush(); assert.equal(recorder.state, 'testing');
  await h.advance(3000); const sample = await checking;
  assert.equal(sample.working, true); assert.ok(sample.blob.size > 0); assert.equal(sample.durationSeconds, 3);
  assert.equal(h.events.clips.length, 0); assert.equal(h.storageWrites(), 0);
  assert.equal(h.recognitions.length, 0); assert.equal(h.streams[0].track.readyState, 'ended');
  assert.ok(h.events.levels.some(level => level > 0)); assert.ok(h.contexts.every(context => context.closed));
});

test('pagehide stops capture immediately and revokes playback URLs', async () => {
  const h = harness(); const recorder = h.create();
  await recorder.start('p1-0'); await recorder.stop(); const url = await recorder.objectURL('p1-0');
  await recorder.start('p1-1', {transcription: true}); h.window.dispatch('pagehide');
  assert.equal(h.streams[1].track.readyState, 'ended'); assert.ok(h.revoked.includes(url));
  await flush(); assert.equal(recorder.state, 'closed');
  assert.equal(await recorder.objectURL('p1-0'), null);
  assert.equal(await recorder.download('p1-0'), false);
});

test('unsupported recording is explicit and never requests microphone access', async () => {
  const h = harness({unsupported: true}); const recorder = h.create();
  assert.equal(recorder.supported().recording, false); await assert.rejects(recorder.start('p1-0'), /unavailable/);
  assert.equal(h.mediaRequests(), 0); assert.equal(h.events.errors[0].code, 'recording-unsupported');
});
