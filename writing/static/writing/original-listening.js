/* Original listening: device voices, stable speaker assignment and recovery.
   Scripts are bundled with the selected test. No recording upload is needed. */
(function () {
  'use strict';
  var source = document.getElementById('listening-scripts');
  if (!source) return;
  var scripts = JSON.parse(source.textContent);
  var form = document.getElementById('test-form');
  var simulation = form.dataset.mode === 'simulation';
  var storageKey = form.dataset.audioKey;
  var play = document.getElementById('audio-play');
  var pause = document.getElementById('audio-pause');
  var partSelect = document.getElementById('audio-part');
  var speed = document.getElementById('audio-speed');
  var status = document.getElementById('audio-status');
  var speakerLabel = document.getElementById('audio-speaker');
  var voiceStatus = document.getElementById('voice-status');
  var selectOne = document.getElementById('voice-one');
  var selectTwo = document.getElementById('voice-two');
  var preview = document.getElementById('voice-preview');
  if (!('speechSynthesis' in window) || !('SpeechSynthesisUtterance' in window)) {
    status.textContent = 'Speech playback is unavailable in this browser. Open this test in a browser with speech synthesis.';
    [play, pause, preview, selectOne, selectTwo].forEach(function (el) { el.disabled = true; });
    voiceStatus.textContent = 'Speech synthesis is not supported.';
    return;
  }
  var synth = window.speechSynthesis;
  var voices = [], generation = 0, playing = false, paused = false, timer = null;
  var manualVoices = [null, null];
  var current = null, queue = [], cursor = 0, speakers = [];
  var saved = {part: String(partSelect.value), cursor: 0, completed: []};
  try { if (simulation) saved = Object.assign(saved, JSON.parse(localStorage.getItem(storageKey) || '{}')); } catch (_) {}
  var availableParts = Array.from(partSelect.options).map(function (o) { return o.value; });
  if (!availableParts.includes(String(saved.part))) saved.part = availableParts[0];
  saved.completed = (Array.isArray(saved.completed) ? saved.completed : []).filter(function (p) { return availableParts.includes(p); });
  if (simulation) { partSelect.value = saved.part; partSelect.disabled = true; speed.disabled = true; pause.disabled = true; }

  function persist() { if (simulation) { try { localStorage.setItem(storageKey, JSON.stringify(saved)); } catch (_) {} } }
  function chooseStored(select, name, fallback) {
    var preference = '';
    try { preference = localStorage.getItem(name) || ''; } catch (_) {}
    if (voices.some(function (v) { return v.voiceURI === preference; })) select.value = preference;
    else if (voices[fallback]) select.value = voices[fallback].voiceURI;
  }
  function populateVoices() {
    var previousOne = selectOne.value, previousTwo = selectTwo.value;
    voices = synth.getVoices().filter(function (voice) { return /^en(?:[-_]|$)/i.test(voice.lang); });
    // UK English first, then other English accents, in a stable order.
    voices.sort(function (a, b) { return Number(!/^en[-_]GB/i.test(a.lang)) - Number(!/^en[-_]GB/i.test(b.lang)) || a.name.localeCompare(b.name); });
    [selectOne, selectTwo].forEach(function (select) {
      select.replaceChildren();
      voices.forEach(function (voice) {
        var option = document.createElement('option'); option.value = voice.voiceURI;
        option.textContent = voice.name + ' (' + voice.lang + ')'; select.append(option);
      });
      if (!voices.length) { var option = document.createElement('option'); option.value = ''; option.textContent = 'No English voice found'; select.append(option); }
    });
    chooseStored(selectOne, 'ielts-voice-one', 0);
    chooseStored(selectTwo, 'ielts-voice-two', voices.length > 1 ? 1 : 0);
    // Preserve an explicit choice (including when storage is blocked), or
    // voices already in use. An automatically selected single voice should
    // not prevent the second selector using a newly available second voice.
    var preserveOne = manualVoices[0] || (playing ? previousOne : null);
    var preserveTwo = manualVoices[1] || (playing ? previousTwo : null);
    if (voices.some(function (v) { return v.voiceURI === preserveOne; })) selectOne.value = preserveOne;
    if (voices.some(function (v) { return v.voiceURI === preserveTwo; })) selectTwo.value = preserveTwo;
    if (!voices.length) voiceStatus.textContent = 'No English voices are available yet. Enable an English speech voice on your device, then reload. Your answers remain saved.';
    else if (voices.length === 1) voiceStatus.textContent = 'One English voice is available. Speakers use different pitches. Install a second English voice for two distinct voices.';
    else if (selectOne.value === selectTwo.value) voiceStatus.textContent = 'Both speakers use the same voice with different pitches. Choose different voices for more contrast.';
    else voiceStatus.textContent = 'Two English voices are ready. Preview them or choose your preferred accents.';
    preview.disabled = !voices.length || playing;
    play.disabled = !voices.length || (simulation && saved.completed.length === availableParts.length);
  }
  populateVoices();
  synth.addEventListener('voiceschanged', populateVoices);
  [selectOne, selectTwo].forEach(function (select, index) {
    select.addEventListener('change', function () {
      manualVoices[index] = select.value;
      try { localStorage.setItem(index ? 'ielts-voice-two' : 'ielts-voice-one', select.value); } catch (_) {}
      voiceStatus.textContent = selectOne.value === selectTwo.value ? 'Both speakers use the same voice with different pitches. Choose different voices for more contrast.' : 'Different voices selected for the two speakers.';
    });
  });

  function chunks(text) {
    // Split on sentence endings followed by whitespace, not decimal points
    // inside numbers (12.50) or addresses. Keep the punctuation in speech.
    var sentences = String(text).match(/.+?(?:[.!?](?:\s+|$)|$)/g) || [String(text)];
    var result = [];
    sentences.forEach(function (sentence) {
      var words = sentence.trim().split(/\s+/), fragment = '';
      words.forEach(function (word) {
        if (fragment.length + word.length > 180 && fragment) { result.push(fragment); fragment = ''; }
        fragment += (fragment ? ' ' : '') + word;
      });
      if (fragment) result.push(fragment);
    });
    return result;
  }
  function createQueue(part) {
    speakers = [];
    queue = [];
    (scripts[part] || []).forEach(function (line) {
      if (!speakers.includes(line.speaker)) speakers.push(line.speaker);
      chunks(line.text).forEach(function (text, index) { queue.push({text: text, speaker: line.speaker, newTurn: index === 0}); });
    });
  }
  function setRunning(value) {
    playing = value;
    selectOne.disabled = value; selectTwo.disabled = value; preview.disabled = value || !voices.length;
    if (!simulation) partSelect.disabled = false;
  }
  function stop() {
    generation += 1; clearTimeout(timer); timer = null; paused = false;
    synth.cancel();
    // cancel() clears utterances but does not reset the synthesis paused
    // state. A new part or preview must not inherit an earlier pause.
    if (synth.paused) synth.resume();
    current = null; setRunning(false);
  }
  function makeUtterance(text, speakerIndex) {
    var utterance = new SpeechSynthesisUtterance(text);
    var id = speakerIndex % 2 ? selectTwo.value : selectOne.value;
    var voice = voices.find(function (v) { return v.voiceURI === id; });
    if (voice) { utterance.voice = voice; utterance.lang = voice.lang; }
    else utterance.lang = 'en-GB';
    utterance.rate = simulation ? 1 : Number(speed.value);
    var volume = document.getElementById('exam-listening-volume');
    utterance.volume = volume ? Math.max(0, Math.min(1, Number(volume.value))) : 1;
    utterance.pitch = selectOne.value === selectTwo.value ? (speakerIndex % 2 ? 1.15 : 0.88) : 1;
    return utterance;
  }
  function finishedPart(token) {
    var part = String(partSelect.value);
    if (!saved.completed.includes(part)) saved.completed.push(part);
    saved.cursor = 0;
    persist();
    status.textContent = 'Part ' + part + ' finished.';
    speakerLabel.textContent = '';
    if (simulation) {
      var next = availableParts.find(function (p) { return !saved.completed.includes(p); });
      if (next) {
        saved.part = next; partSelect.value = next; saved.cursor = 0; persist();
        status.textContent += ' You have 30 seconds to read the next part.';
        timer = setTimeout(function () { if (token === generation) startPart(next, false); }, 30000);
      } else {
        setRunning(false); play.disabled = true; play.textContent = 'Audio complete';
        status.textContent = 'All selected parts have finished. Check your answers and submit when ready.';
      }
    } else { setRunning(false); play.textContent = 'Replay part'; }
  }
  function speakNext(token) {
    if (token !== generation || paused) return;
    if (cursor >= queue.length) { current = null; finishedPart(token); return; }
    var item = queue[cursor];
    current = makeUtterance(item.text, speakers.indexOf(item.speaker));
    speakerLabel.textContent = item.speaker;
    current.onstart = function () {
      if (token !== generation) return;
      status.textContent = 'Playing Part ' + partSelect.value + ' · ' + item.speaker;
      // The timer starts only once speech actually begins. A rejected
      // speech request or the separate voice preview must not start it.
      window.dispatchEvent(new Event('ielts-listening-started'));
    };
    current.onend = function () {
      if (token !== generation) return;
      current = null; cursor += 1; saved.cursor = cursor; persist();
      if (!paused) timer = setTimeout(function () { speakNext(token); }, queue[cursor] && queue[cursor].newTurn ? 360 : 80);
    };
    current.onerror = function (event) {
      if (token !== generation) return;
      // Our own cancellations have already changed the token. A browser
      // interruption with the current token must leave a usable Resume
      // button, and late callbacks must not advance the saved sentence.
      stop();
      status.textContent = 'Audio stopped (' + event.error + '). Press Resume audio to continue from this sentence.';
      play.textContent = 'Resume audio';
    };
    synth.speak(current);
  }
  function startPart(part, resume) {
    if (!voices.length) { populateVoices(); if (!voices.length) return; }
    stop();
    if (simulation && saved.completed.includes(String(part))) return;
    partSelect.value = String(part);
    createQueue(String(part));
    if (!queue.length) { status.textContent = 'No script is available for this part.'; return; }
    cursor = resume ? Math.max(0, Math.min(Math.floor(Number(saved.cursor)) || 0, queue.length)) : 0;
    saved.part = String(part); saved.cursor = cursor; persist();
    setRunning(true); play.textContent = simulation ? 'Playing…' : 'Restart part';
    speakNext(generation);
  }
  play.addEventListener('click', function () {
    if (paused) {
      paused = false; setRunning(true); pause.textContent = 'Pause';
      if (current) synth.resume(); else speakNext(generation);
      status.textContent = 'Playing Part ' + partSelect.value + '…';
      return;
    }
    if (playing && simulation) return;
    startPart(partSelect.value, simulation || play.textContent === 'Resume audio');
  });
  pause.addEventListener('click', function () {
    if (simulation || !playing) return;
    paused = true; clearTimeout(timer); timer = null; synth.pause();
    status.textContent = 'Paused. Press Play to continue.'; play.textContent = 'Play';
  });
  partSelect.addEventListener('change', function () {
    stop(); saved.cursor = 0;
    status.textContent = 'Press Play for Part ' + partSelect.value + '.'; play.textContent = 'Play'; speakerLabel.textContent = '';
  });
  preview.addEventListener('click', function () {
    if (playing || !voices.length) return;
    stop(); var token = generation;
    var first = makeUtterance('Hello. I will be the first speaker in your listening practice.', 0);
    var second = makeUtterance('And I will be the second speaker. Check that you can hear us clearly.', 1);
    first.onend = function () { if (token === generation) { current = second; synth.speak(second); } };
    second.onend = function () { if (token === generation) current = null; };
    current = first; synth.speak(first);
  });
  function submit() { stop(); try { localStorage.removeItem(storageKey); } catch (_) {} }
  form.addEventListener('submit', submit);
  window.addEventListener('ielts-exam-submit', submit);
  window.addEventListener('beforeunload', stop);
})();
