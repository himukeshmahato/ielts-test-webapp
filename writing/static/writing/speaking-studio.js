/* Guided original speaking rehearsal. The microphone is never opened on load. */
(function () {
  'use strict';
  var source = document.getElementById('speaking-config');
  var Flow = window.IELTSSpeakingFlow, VAD = window.IELTSSpeakingVAD;
  if (!source || !Flow) return;
  var config;
  try { config = JSON.parse(source.textContent); } catch (_) { return; }
  if (!config || !config.sessionKey) return;
  var rows = Flow.questions(config), simulation = config.mode === 'simulation';
  if (!rows.length) return;
  var el = function (id) { return document.getElementById('speaking-' + id); };
  var studio = el('studio'), setup = el('setup'), session = el('session'), review = el('review');
  var answer = el('answer'), primary = el('primary'), pauseButton = el('pause');
  var voiceSelect = el('voice'), readPrompts = el('read-prompts'), transcribe = el('transcribe'), typed = el('typed');
  var handsFree = el('hands-free'), silence = el('silence'), volume = el('volume'), soundConfirm = el('sound-confirm');
  var form = document.getElementById('speaking-form');
  var draftKey = config.sessionKey;
  var generation = 0, speechGeneration = 0, speechResolve = null, speechTimer = null, utterance = null;
  var recorder = null, recorderScope = '', recorderReady = null, clips = new Map(), missingClips = new Set();
  var savedDraft = null, state, running = false, lastTick = Date.now(), lastSaved = 0, busy = false;
  var screen = 'setup', submitted = false, micReady = false, micSampleURL = '', recordingKey = null;
  var promptBlocked = false, microphoneBlocked = false, launching = false, transcriptReceived = false, voices = [];
  var calibration = null, calibrationPassed = false, noiseProfile = null, activity = null, turnDetector = null, lastVadAt = 0, answerStartedAt = 0, noSpeechWarned = false, meterUnavailable = false, lastVadPaint = 0;
  var support = {recording: false, transcription: false, storage: false, levels: false, vad: false};
  var synth = window.speechSynthesis;
  var speechSupported = !!(synth && window.SpeechSynthesisUtterance);
  if (!config.fresh) {
    try { savedDraft = Flow.restore(JSON.parse(localStorage.getItem(draftKey) || 'null'), config, rows); } catch (_) {}
  }

  function uuid() {
    if (window.crypto && window.crypto.randomUUID) return window.crypto.randomUUID();
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
      var r = Math.floor(Math.random() * 16);
      return (c === 'x' ? r : (r & 3) | 8).toString(16);
    });
  }
  state = savedDraft || Flow.create(config, rows, uuid());
  state.clipMeta = state.clipMeta || {};
  if (savedDraft) {
    try {
      var rawDraft = JSON.parse(localStorage.getItem(draftKey) || '{}');
      rows.forEach(function (q) {
        var meta = (rawDraft.clipMeta || {})[q.key];
        if (meta && typeof meta === 'object') state.clipMeta[q.key] = {
          questionKey: q.key, durationSeconds: Math.max(0, Number(meta.durationSeconds) || 0),
          mimeType: String(meta.mimeType || '').slice(0, 100), size: Math.max(0, Number(meta.size) || 0),
          saved: meta.saved === true, updatedAt: String(meta.updatedAt || '').slice(0, 40)
        };
      });
    } catch (_) {}
    el('resume').hidden = false;
    el('resume-detail').textContent = state.completed.length + ' of ' + rows.length + ' responses finished · ' + Flow.formatTime(state.elapsed) + ' used.';
    el('begin').textContent = 'Start a new sitting';
  }
  typed.checked = state.typed;
  handsFree.checked = state.handsFree; silence.value = String(state.silenceSeconds); volume.value = String(state.volume);
  if (el('time-limit')) el('time-limit').value = String(state.durationSeconds);
  el('notes').value = state.notes;
  el('typed-note').hidden = !typed.checked;

  function current() { return rows[state.current]; }
  function notify(text, error) {
    el('message').textContent = text || '';
    el('message').hidden = !text;
    el('message').classList.toggle('error', !!error);
  }
  function saveDraft() {
    state.updatedAt = Date.now();
    try {
      localStorage.setItem(draftKey, JSON.stringify(state));
      el('save-status').textContent = 'Draft saved on this device';
    } catch (_) {
      el('save-status').textContent = 'Browser draft storage is unavailable — download your transcript before leaving.';
    }
    if (config.fresh && window.history && window.location) {
      try {
        var cleanURL = new URL(window.location.href); cleanURL.searchParams.delete('fresh');
        window.history.replaceState(null, '', cleanURL.toString()); config.fresh = false;
      } catch (_) {}
    }
  }
  function clipMetadata(clip) {
    return {questionKey: clip.questionKey, durationSeconds: clip.durationSeconds || 0,
      mimeType: clip.mimeType || '', size: clip.size || 0, saved: clip.saved === true,
      updatedAt: clip.updatedAt || ''};
  }
  function updateMeter(level) {
    var now = Date.now();
    var percent = Math.max(0, Math.min(100, Math.round(Math.sqrt(Math.max(0, Number(level) || 0)) * 100)));
    el('mic-meter').setAttribute('aria-valuenow', String(percent));
    el('mic-meter').querySelector('span').style.width = percent + '%';
    el('live-meter').setAttribute('aria-valuenow', String(percent));
    el('live-meter').querySelector('span').style.width = percent + '%';
    if (calibration && now - calibration.startedAt >= 1000) {
      el('mic-status').textContent = 'Now say: I am ready for my speaking practice.';
    }
  }
  function silenceLimit() { return current().part === 2 ? Math.max(5, state.silenceSeconds) : state.silenceSeconds; }
  function vadStatus(label, message) {
    var status=el('voice-activity'), badge=el('vad-state');
    if(status.textContent!==message)status.textContent=message;
    if(badge&&badge.textContent!==label){badge.textContent=label;badge.dataset.state=label.toLowerCase();}
  }
  function onVadFrame(event) {
    if (event.kind === 'test') return;
    if (event.questionKey !== recordingKey || screen !== 'session' || state.phase !== 'response' ||
        state.typed || !state.handsFree || !running || busy || !turnDetector) return;
    var now=Date.now();
    lastVadAt=now;meterUnavailable=false;
    activity=turnDetector.push(event.voice);
    if (activity.complete) {
      vadStatus('Saving','Answer complete — saving and moving to the next question.');
      finishAnswer('vad');return;
    }
    if(now-lastVadPaint<100)return;
    lastVadPaint=now;
    var progress=el('silence-progress');
    if(progress){
      progress.hidden=!activity.hasSpeech;
      progress.max=silenceLimit()*1000;
      progress.value=Math.min(progress.max,activity.quietMs);
    }
    if(!activity.hasSpeech)vadStatus('Waiting',event.noise?'Background noise detected. Waiting for your voice.':noSpeechWarned?'No clear speech yet. Speak clearly when ready, or use Finish answer.':'Waiting for you to begin speaking. No answer will be skipped because of initial silence.');
    else if(activity.voice||activity.quietMs<200)vadStatus('Speaking','Speech detected — continue naturally.');
    else vadStatus('Pause',(event.noise?'Background noise ignored. ':'')+'Moving on in '+activity.remaining+'s. Resume speaking to reset the countdown.');
  }
  function scopeKey() { return config.sessionKey + ':' + state.sessionId; }
  async function ensureRecorder() {
    var scope = scopeKey();
    if (recorder && recorderScope === scope) { if (recorderReady) await recorderReady; return recorder; }
    if (recorder) await recorder.release();
    clips = new Map(); missingClips = new Set();
    if (!window.IELTSSpeakingRecorder) return null;
    recorderScope = scope;
    var creationScope = scope;
    recorder = window.IELTSSpeakingRecorder.create({
      sessionKey: scope,
      onLevel: updateMeter,
      onLevelStatus: function (event) {
        if (creationScope !== recorderScope || screen !== 'session' || state.phase !== 'response' || !state.handsFree) return;
        meterUnavailable = !event.available;
        if (!event.available) el('voice-activity').textContent = event.message || 'Voice monitoring unavailable. Use Finish answer.';
      },
      onVadFrame: function (event) {
        if (creationScope === recorderScope) onVadFrame(event);
      },
      onState: function (event) {
        if (creationScope !== recorderScope) return;
        if (event.state === 'requesting') el('mic-status').textContent = 'Allow microphone access when your browser asks.';
        if (event.state === 'testing') {
          calibration = {startedAt: Date.now()};
          el('mic-status').textContent = 'Stay quiet for one second while we check the background level…';
        }
        if (event.state === 'recording') el('mic-status').textContent = 'Microphone is recording your answer.';
      },
      onTranscript: function (event) {
        if (creationScope !== recorderScope || event.questionKey !== recordingKey) return;
        if (!Object.prototype.hasOwnProperty.call(state.answers, event.questionKey)) return;
        transcriptReceived = true;
        state.answers[event.questionKey] = String(event.finalText || '');
        if (current().key === event.questionKey && screen === 'session') {
          answer.value = state.answers[event.questionKey];
          el('interim').textContent = event.interimText || (event.recognitionState === 'off' ? 'Live transcription is off. Audio is still recorded for review.' : event.recognitionState === 'unsupported' || event.recognitionState === 'unavailable' ? 'Live transcription unavailable. Listen to the recording in review.' : '');
        }
        saveDraft();
      },
      onClip: function (clip) {
        if (creationScope !== recorderScope || !rows.some(function (q) { return q.key === clip.questionKey; })) return;
        clips.set(clip.questionKey, clip); missingClips.delete(clip.questionKey);
        state.clipMeta[clip.questionKey] = clipMetadata(clip);
        state.durations[clip.questionKey] = clip.durationSeconds || 0;
        state.sources[clip.questionKey] = 'recorded';
        if (!state.answers[clip.questionKey] && clip.finalText) state.answers[clip.questionKey] = clip.finalText;
        saveDraft();
      },
      onError: function (event) {
        if (creationScope !== recorderScope) return;
        if (event.code === 'storage-unavailable') {
          notify(event.message, true);
          return;
        }
        if (/transcription|recognition/.test(event.code || '')) {
          el('transcription-note').textContent = event.message;
          if (screen === 'session') el('interim').textContent = 'Live transcription stopped. You can type the transcript in review.';
          return;
        }
        notify(event.message || 'The microphone needs attention. Your saved answers remain available.', true);
        micReady = false; microphoneBlocked = true;
        if (screen === 'session' && state.phase === 'response' && !busy) pauseSession(true);
      }
    });
    support = recorder.supported();
    var activeRecorder = recorder;
    recorderReady = (async function () {
    try {
      var restored = await activeRecorder.loadClips();
      if (creationScope !== recorderScope) return;
      (restored || []).forEach(function (clip) {
        if (!rows.some(function (q) { return q.key === clip.questionKey; })) return;
        var expected = state.clipMeta[clip.questionKey];
        if (expected && Date.parse(expected.updatedAt) > Date.parse(clip.updatedAt || '') && expected.saved === false) {
          missingClips.add(clip.questionKey); return;
        }
        clips.set(clip.questionKey, clip); state.clipMeta[clip.questionKey] = clipMetadata(clip);
        if (!state.answers[clip.questionKey] && clip.finalText) state.answers[clip.questionKey] = clip.finalText;
      });
    } catch (_) {
      el('save-status').textContent = 'Recording storage is unavailable. Download recordings before leaving.';
    }
    })();
    await recorderReady;
    return recorder;
  }
  function configureSupport() {
    if (!support.recording) {
      typed.checked = true;
      el('mic-test').disabled = true;
      el('mic-status').textContent = 'Recording is unavailable in this browser. You can practise with typed answers.';
    }
    if (!support.transcription) {
      transcribe.checked = false; transcribe.disabled = true;
      el('transcription-note').textContent = 'Live transcription is unavailable in this browser. You can record and then type your transcript in review.';
    }
    handsFree.disabled = !support.recording || !support.vad || !VAD;
    if (handsFree.disabled) {
      handsFree.checked = false;
      el('hands-free-note').textContent = 'Hands-free voice detection is unavailable in this browser. Use Finish answer; timed simulation limits still work.';
    }
    el('typed-note').hidden = !typed.checked;
  }

  function cancelSpeech() {
    speechGeneration += 1;
    clearTimeout(speechTimer); speechTimer = null;
    if (speechResolve) { var resolve = speechResolve; speechResolve = null; resolve('cancelled'); }
    if (speechSupported) { synth.cancel(); if (synth.paused) synth.resume(); }
    utterance = null;
  }
  function loadVoices() {
    if (!speechSupported) {
      readPrompts.checked = false; readPrompts.disabled = true; voiceSelect.disabled = true;
      el('voice-preview').disabled = true;
      el('voice-status').textContent = 'Spoken prompts are unavailable. Every question is still shown on screen.';
      return;
    }
    var selected = voiceSelect.value;
    try { selected = localStorage.getItem('ielts-speaking-examiner-voice') || selected; } catch (_) {}
    voices = synth.getVoices().filter(function (voice) { return /^en(?:[-_]|$)/i.test(voice.lang); });
    voices.sort(function (a, b) { return Number(!/^en[-_]GB/i.test(a.lang)) - Number(!/^en[-_]GB/i.test(b.lang)) || a.name.localeCompare(b.name); });
    voiceSelect.replaceChildren();
    voices.forEach(function (voice) {
      var option = document.createElement('option'); option.value = voice.voiceURI;
      option.textContent = voice.name + ' (' + voice.lang + ')'; voiceSelect.append(option);
    });
    if (!voices.length) {
      var none = document.createElement('option'); none.value = ''; none.textContent = 'No English voice available'; voiceSelect.append(none);
      el('voice-status').textContent = 'No English voice is available yet. You can still begin with the written questions.';
    } else {
      if (voices.some(function (voice) { return voice.voiceURI === selected; })) voiceSelect.value = selected;
      el('voice-status').textContent = 'Synthetic examiner voice ready. Play a sound check before you begin.';
    }
    voiceSelect.disabled = !voices.length;
    el('voice-preview').disabled = !voices.length;
  }
  function speechChunks(text) {
    var pieces = [], fragment = '';
    String(text).split(/\s+/).forEach(function (word) {
      if (fragment.length + word.length > 160 && fragment) { pieces.push(fragment); fragment = ''; }
      fragment += (fragment ? ' ' : '') + word;
    });
    if (fragment) pieces.push(fragment);
    return pieces;
  }
  function say(text, onStart) {
    cancelSpeech();
    if (!speechSupported || !voices.length || !readPrompts.checked) return Promise.resolve('silent');
    var token = speechGeneration, pieces = speechChunks(text), began = false, finished = false;
    return new Promise(function (resolve) {
      speechResolve = resolve;
      function finish(result) {
        if (token !== speechGeneration || finished) return;
        finished = true;
        clearTimeout(speechTimer); speechTimer = null; speechResolve = null; utterance = null;
        resolve(result);
      }
      function next() {
        if (token !== speechGeneration || finished) return;
        if (!pieces.length) { finish('ended'); return; }
        utterance = new SpeechSynthesisUtterance(pieces.shift());
        var voice = voices.find(function (v) { return v.voiceURI === voiceSelect.value; });
        if (voice) { utterance.voice = voice; utterance.lang = voice.lang; } else utterance.lang = 'en-GB';
        utterance.rate = 0.98;
        utterance.volume = Math.max(0, Math.min(1, Number(volume.value)));
        speechTimer = setTimeout(function () { finish('error'); synth.cancel(); }, 18000);
        utterance.onstart = function () {
          if (token !== speechGeneration || finished) return;
          if (!began) { began = true; if (onStart) onStart(); }
        };
        utterance.onend = function () { if (token === speechGeneration && !finished) { clearTimeout(speechTimer); next(); } };
        utterance.onerror = function () { finish('error'); };
        try { synth.speak(utterance); } catch (_) { finish('error'); }
      }
      next();
    });
  }

  function syncTime() {
    var now = Date.now(), seconds = Math.max(0, (now - lastTick) / 1000);
    lastTick = now;
    if (!running) return;
    state.elapsed += seconds;
    state.phaseElapsed += seconds;
    if (simulation && current().part !== 2) state.partRemaining[current().part] = Math.max(0, state.partRemaining[current().part] - seconds);
    if (state.phase === 'preparation' || (state.phase === 'response' && state.phaseRemaining > 0)) state.phaseRemaining = Math.max(0, state.phaseRemaining - seconds);
  }
  function stopClock() { syncTime(); running = false; }
  function startClock() { lastTick = Date.now(); running = true; }
  function activeScreen(name) {
    screen = name; setup.hidden = name !== 'setup'; session.hidden = name !== 'session'; review.hidden = name !== 'review';
  }
  function renderNavigation() {
    var nav = el('question-nav'); nav.replaceChildren();
    Flow.parts(config).forEach(function (part) {
      var group = document.createElement('div'); group.className = 'speaking-nav-group';
      var heading = document.createElement('h3'); heading.textContent = 'Part ' + part;
      var buttons = document.createElement('div'); buttons.className = 'speaking-nav-items';
      rows.forEach(function (question, index) {
        if (question.part !== part) return;
        var button = document.createElement('button'); button.type = 'button'; button.className = 'speaking-nav-item';
        button.textContent = question.part === 2 ? 'Cue' : question.ordinal;
        button.setAttribute('aria-label', 'Part ' + part + (part === 2 ? ' cue card' : ', question ' + question.ordinal));
        button.classList.toggle('is-complete', state.completed.includes(question.key));
        button.classList.toggle('is-current', state.current === index);
        button.classList.toggle('is-flagged', state.flagged.includes(question.key));
        if (state.current === index) button.setAttribute('aria-current', 'step');
        button.disabled = simulation || busy;
        button.addEventListener('click', function () { moveTo(index, false); });
        buttons.append(button);
      });
      group.append(heading, buttons); nav.append(group);
    });
    el('progress-fill').style.width = (100 * state.completed.length / rows.length) + '%';
    el('completion-count').textContent = state.completed.length + ' of ' + rows.length + ' answers completed';
  }
  function renderQuestion(focus) {
    var question = current();
    el('part-label').textContent = 'Part ' + question.part;
    el('session-title').textContent = question.title;
    el('question-number').textContent = question.part === 2 ? 'Your cue card' : 'Question ' + question.ordinal + ' of ' + rows.filter(function (q) { return q.part === question.part; }).length;
    el('question').textContent = question.prompt;
    el('cue').hidden = question.part !== 2;
    el('cue-bullets').replaceChildren();
    question.bullets.forEach(function (bullet) { var li = document.createElement('li'); li.textContent = bullet; el('cue-bullets').append(li); });
    el('cue-closing').textContent = question.closing;
    answer.value = state.answers[question.key] || '';
    el('interim').textContent = '';
    el('flag').setAttribute('aria-pressed', state.flagged.includes(question.key) ? 'true' : 'false');
    el('flag').textContent = state.flagged.includes(question.key) ? '★ Flagged for review' : '☆ Review later';
    renderPhase(); renderNavigation();
    if (focus) el('question').focus({preventScroll: true});
  }
  function renderPhase() {
    var phase = state.phase, q = current();
    studio.classList.toggle('is-paused', phase === 'paused');
    el('record-indicator').classList.toggle('is-recording', phase === 'response' && !state.typed && recorder && recorder.state === 'recording');
    el('repeat').hidden = simulation;
    el('repeat').disabled = busy || phase === 'response' || !voices.length;
    el('pause').textContent = phase === 'paused' ? 'Resume' : 'Pause';
    el('pause').disabled = busy || ['setup', 'review', 'submitted'].includes(phase);
    el('open-review').disabled = busy;
    primary.disabled = busy;
    answer.readOnly = !state.typed && (phase === 'response' || phase === 'prompt' || simulation);
    el('current-transcript').hidden = simulation && !state.typed && !transcribe.checked && phase !== 'paused';
    el('mic-fallback').hidden = !microphoneBlocked || state.typed || phase !== 'paused';
    el('live-input').hidden = phase !== 'response' || state.typed;
    el('answer-note').textContent = state.typed ? 'Text practice — your voice is not being assessed.' : transcribe.checked ? 'Correct recognition mistakes in the final review.' : 'Live transcription is off; audio is still recorded. Listen back in review.';
    el('phase-label').textContent = {prompt:'Examiner',preparation:'Prepare',response:'Your turn',paused:'Paused',review:'Review',setup:'Ready'}[phase] || 'Ready';
    if (phase === 'prompt') {
      primary.textContent = 'Continue to answer'; primary.disabled = busy;
      el('examiner-status').textContent = 'Asking your next question';
      el('response-state').textContent = 'Listen to the examiner';
      el('response-hint').textContent = 'Your microphone is off while the examiner speaks.';
    } else if (phase === 'preparation') {
      primary.textContent = 'I’m ready — start speaking';
      el('examiner-status').textContent = 'Use this minute to organise your ideas';
      el('response-state').textContent = 'Preparation time';
      el('response-hint').textContent = 'Make a few notes. Recording begins when preparation ends.';
    } else if (phase === 'response') {
      primary.textContent = 'Finish answer →';
      el('examiner-status').textContent = 'Listening to your answer';
      el('response-state').textContent = state.typed ? 'Text response' : 'Recording your answer';
      el('response-hint').textContent = state.typed ? 'Write naturally, then finish this answer.' : 'Speak naturally. Your voice is being recorded.';
      if (!state.typed && !state.handsFree) el('voice-activity').textContent = 'Hands-free is off. Use Finish answer when you are ready. Timed limits still apply.';
    } else if (phase === 'paused') {
      primary.textContent = promptBlocked ? 'Continue without examiner audio' : 'Resume sitting →';
      el('examiner-status').textContent = 'Take a moment; your draft is safe';
      el('response-state').textContent = 'Session paused';
      el('response-hint').textContent = state.completed.includes(q.key) ? 'This response was saved. Resume continues to the next question.' : 'Resume when you are ready to continue.';
    }
    renderClocks();
  }
  function renderClocks() {
    var remaining = Math.max(0, state.durationSeconds - state.elapsed);
    el('clock-label').textContent = state.durationSeconds ? 'Time remaining' : 'Time used';
    el('clock').textContent = Flow.formatTime(state.durationSeconds ? remaining : state.elapsed);
    el('clock').parentElement.classList.toggle('is-low', state.durationSeconds > 0 && remaining < 60);
    var timed = state.phase === 'preparation' || (state.phase === 'response' && (current().part === 2 || simulation && !state.handsFree));
    el('phase-clock-label').textContent = state.phase === 'preparation' ? 'Preparation time' : timed ? 'Time for this answer' : state.phase === 'prompt' ? 'Examiner' : 'Answer time';
    el('phase-clock').textContent = state.phase === 'prompt' ? '—' : Flow.formatTime(timed ? state.phaseRemaining : state.phaseElapsed);
  }
  async function stopMedia() {
    cancelSpeech();
    stopPlayback();
    var captured = null;
    if (recorder) {
      try { captured = await recorder.stop(); } catch (_) {}
    }
    recordingKey = null;
    updateMeter(0);
    return captured;
  }
  function stopPlayback() {
    studio.querySelectorAll('audio').forEach(function (player) { player.pause(); });
  }

  async function checkMicrophone() {
    if (busy) return false;
    busy = true; calibrationPassed = false; noiseProfile = null; cancelSpeech(); stopPlayback(); el('mic-test').disabled = true; el('begin').disabled = true;
    if (window.IELTSSpeakingRecorder && window.IELTSSpeakingRecorder.prepareLevels) window.IELTSSpeakingRecorder.prepareLevels();
    try {
      await ensureRecorder();
      if (!recorder || !support.recording) { configureSupport(); return false; }
      var sample = await recorder.testMicrophone();
      if (!sample) return false;
      micReady = true; microphoneBlocked = false;
      var check = sample.vad || {};
      noiseProfile = check.profile || null;
      calibrationPassed = !check.failed && check.frames >= 150 && check.speechFrames >= 12 && !!noiseProfile;
      calibration = null;
      el('mic-status').textContent = calibrationPassed ? 'Microphone and WebRTC speech detection passed. Background noise calibrated. Play the recording to confirm your voice is clear.' : check.frames < 150 || !noiseProfile ? 'Recording works, but continuous voice detection is unavailable. Retry or choose manual Finish controls.' : 'Your voice was not clearly distinguishable from the background. Retry: stay quiet for one second, then speak at your normal volume close to the microphone.';
      if (sample.blob) {
        if (micSampleURL) URL.revokeObjectURL(micSampleURL);
        micSampleURL = URL.createObjectURL(sample.blob);
        el('mic-sample').src = micSampleURL; el('mic-sample').hidden = false;
      }
      return true;
    } catch (_) { micReady = false; return false; }
    finally { calibration = null; busy = false; el('mic-test').disabled = !support.recording; el('begin').disabled = launching; }
  }

  var selectionForm = document.getElementById('speaking-selection-form');
  function chosenParts() {
    return selectionForm ? Array.from(selectionForm.querySelectorAll('input[name="parts"]:checked')).map(function (box) { return Number(box.value); }) : Flow.parts(config);
  }
  function selectionPending() {
    if (!selectionForm) return false;
    return JSON.stringify(chosenParts()) !== JSON.stringify(Flow.parts(config)) ||
      document.getElementById('speaking-mode-choice').value !== config.mode;
  }
  function selectionStatus() {
    if (!selectionForm) return;
    var count = chosenParts().length, status = el('selection-status');
    status.hidden = count > 0 && !selectionPending();
    status.textContent = !count ? 'Select at least one part.' : selectionPending() ? 'Apply your selection before beginning.' : '';
    el('apply-selection').disabled = !count;
  }
  function requireAppliedSelection() {
    if (!selectionPending()) return true;
    selectionStatus();
    notify(chosenParts().length ? 'Apply your new part selection before beginning or resuming.' : 'Select at least one speaking part.', true);
    if (chosenParts().length) el('apply-selection').focus();
    else selectionForm.querySelector('input[name="parts"]').focus();
    return false;
  }
  if (selectionForm) {
    selectionForm.addEventListener('change', selectionStatus);
    selectionForm.addEventListener('submit', function (event) {
      if (!chosenParts().length) { event.preventDefault(); selectionStatus(); }
    });
    selectionStatus();
  }

  async function begin(useSaved) {
    if (busy || launching || !requireAppliedSelection()) return;
    launching = true; el('begin').disabled = true; el('resume-button').disabled = true;
    if (window.IELTSSpeakingRecorder && window.IELTSSpeakingRecorder.prepareLevels) window.IELTSSpeakingRecorder.prepareLevels();
    try {
    if (!useSaved && savedDraft) {
      if (!window.confirm('Start a new sitting? Your current draft will be replaced. Review and download any recordings you want to keep first.')) return;
      await stopMedia();
      if (recorder) await recorder.release();
      recorder = null; recorderScope = ''; recorderReady = null; savedDraft = null; micReady = false;
      state = Flow.create(config, rows, uuid()); state.clipMeta = {};
      el('resume').hidden = true; el('notes').value = '';
    }
    state.typed = typed.checked;
    state.handsFree = handsFree.checked && !state.typed && !handsFree.disabled;
    state.silenceSeconds = [3, 5, 7, 10].includes(Number(silence.value)) ? Number(silence.value) : 3;
    state.volume = Number(volume.value);
    if (!useSaved && el('time-limit')) state.durationSeconds = Number(el('time-limit').value);
    if (simulation) state.durationSeconds = Flow.simulationDuration(config);
    await ensureRecorder();
    var oldPhase = state.phase;
    if (useSaved && (['review', 'submitted'].includes(oldPhase) || (state.durationSeconds > 0 && state.elapsed >= state.durationSeconds))) { await showReview(); return; }
    if (state.handsFree && speechSupported && readPrompts.checked && !soundConfirm.checked) {
      notify('Play the examiner sound check and confirm that you heard it before beginning.', true);
      return;
    }
    if (!state.typed && !micReady && !(await checkMicrophone())) {
      notify('Check microphone access, or choose typed answers to continue with text practice.', true);
      return;
    }
    if (state.handsFree && !calibrationPassed) {
      notify('Voice detection needs a clearer microphone check. Retry the check or turn off hands-free to use Finish answer.', true);
      return;
    }
    notify('');
    activeScreen('session');
    if (useSaved && (oldPhase === 'preparation' || (oldPhase === 'paused' && state.resumePhase === 'preparation')) && state.phaseRemaining > 0) {
      state.phase = 'preparation'; renderQuestion(true); startClock(); saveDraft(); return;
    }
    if (useSaved && state.completed.includes(current().key)) {
      var unfinished = rows.findIndex(function (q) { return !state.completed.includes(q.key); });
      if (unfinished < 0) { await showReview(); return; }
      state.current = unfinished;
    }
    await moveTo(state.current, true);
    } finally {
      launching = false; el('begin').disabled = false; el('resume-button').disabled = false;
    }
  }

  async function moveTo(index, automatic) {
    if (index < 0 || index >= rows.length) { await showReview(); return; }
    var token = ++generation, previous = current(), oldPhase = state.phase;
    stopClock(); busy = true;
    if (oldPhase === 'response' && state.typed) state.answers[previous.key] = answer.value;
    await stopMedia();
    if (token !== generation) return;
    if (oldPhase === 'response') {
      if (!state.completed.includes(previous.key)) state.completed.push(previous.key);
      if (state.typed) state.durations[previous.key] = state.phaseElapsed;
    }
    state.current = index; state.phase = 'prompt'; state.phaseElapsed = 0;
    state.phaseRemaining = 0; promptBlocked = false; microphoneBlocked = false; busy = false;
    activeScreen('session'); renderQuestion(true); saveDraft();
    if (simulation && current().part !== 2 && state.partRemaining[current().part] <= 0) { await nextPart(); return; }
    if (!automatic && !simulation) {
      el('examiner-status').textContent = 'Read the question, then begin when you are ready';
      primary.textContent = 'Start this answer';
      return;
    }
    await presentQuestion(token);
  }

  async function presentQuestion(token) {
    if (token === undefined) token = generation;
    busy = false; state.phase = 'prompt'; renderPhase();
    var q = current(), text = q.prompt;
    if (q.part === 2) text = 'Now you have one minute to prepare your long turn. ' + q.prompt + ' You should say: ' + q.bullets.join('. ') + '. ' + q.closing;
    var outcome = await say(text, function () { if (token === generation) startClock(); });
    if (token !== generation || outcome === 'cancelled') return;
    stopClock();
    if (outcome === 'error') {
      promptBlocked = true; state.phase = 'paused'; state.resumePhase = 'prompt';
      notify('The examiner audio could not play. Read the question and choose Continue without examiner audio, or retry the sound check later.', true);
      renderPhase(); saveDraft(); return;
    }
    if (q.part === 2) beginPreparation(); else await startAnswer();
  }

  function beginPreparation() {
    cancelSpeech(); stopClock(); state.phase = 'preparation';
    state.phaseRemaining = 60; state.phaseElapsed = 0; promptBlocked = false;
    renderPhase(); startClock(); saveDraft();
  }

  async function startAnswer() {
    if (busy) return;
    var token = ++generation, q = current();
    stopClock(); cancelSpeech(); stopPlayback(); busy = true; primary.disabled = true; el('repeat').disabled = true;
    var before = state.answers[q.key];
    try {
      if (!state.typed) {
        await ensureRecorder();
        recordingKey = q.key; transcriptReceived = false;
        var result = await recorder.start(q.key, {transcription: transcribe.checked, language: 'en-GB', vad: state.handsFree, noiseProfile: noiseProfile});
        if (token !== generation || !result) { recordingKey = null; return; }
        // A fresh take replaces its transcript. The recorder preserves the
        // previous audio until a valid new clip is available.
        if (!transcriptReceived) state.answers[q.key] = '';
        answer.value = state.answers[q.key];
        state.sources[q.key] = 'recorded';
      } else state.sources[q.key] = 'typed';
      var left = rows.slice(state.current).filter(function (row) { return row.part === q.part; }).length;
      // Individual Part 1/3 windows must never drive hands-free progression.
      state.phaseRemaining = state.handsFree && q.part !== 2 ? 0 : Flow.responseSeconds(q, state.partRemaining[q.part], left, simulation);
      state.phaseElapsed = 0; state.phase = 'response'; promptBlocked = false; microphoneBlocked = false; activity = null;
      answerStartedAt = Date.now(); lastVadAt = answerStartedAt; noSpeechWarned = false; meterUnavailable = false; lastVadPaint=0;
      turnDetector=state.handsFree&&!state.typed?VAD.turn(silenceLimit()):null;
      var silenceBar=el('silence-progress');if(silenceBar){silenceBar.hidden=true;silenceBar.value=0;}
      vadStatus(state.handsFree?'Waiting':'Manual',state.handsFree?'Waiting for your voice…':'Use Finish answer when you are ready.');
      notify(''); startClock(); saveDraft();
      if (state.typed) answer.focus();
    } catch (_) {
      recordingKey = null; state.answers[q.key] = before; answer.value = before;
      state.phase = 'paused'; state.resumePhase = 'prompt'; microphoneBlocked = true;
      notify('The microphone could not start. Allow access and Resume, or use the typed-answer option below.', true);
    } finally { busy = false; renderPhase(); }
  }

  async function finishAnswer(reason) {
    if (busy || state.phase !== 'response') return;
    var token = ++generation, q = current();
    stopClock(); busy = true; renderPhase();
    if (state.typed) state.answers[q.key] = answer.value;
    var captured = await stopMedia();
    if (token !== generation) return;
    if (reason === 'vad' && !state.typed && (!captured || !captured.size)) {
      busy=false;state.phase='paused';state.resumePhase='prompt';microphoneBlocked=true;
      notify('Speech ended, but no usable recording was saved. Resume to retry this question rather than skipping it.',true);
      renderPhase();renderNavigation();saveDraft();return;
    }
    if (!state.completed.includes(q.key)) state.completed.push(q.key);
    if (state.typed) state.durations[q.key] = state.phaseElapsed;
    saveDraft(); busy = false;
    if (state.current + 1 >= rows.length) await showReview();
    else await moveTo(state.current + 1, true);
  }

  async function nextPart() {
    if (busy) return;
    var part = current().part, next = rows.findIndex(function (q) { return q.part > part; });
    if (state.phase === 'response') {
      stopClock(); busy = true; await stopMedia(); busy = false;
      if (!state.completed.includes(current().key)) state.completed.push(current().key);
    }
    if (next < 0) await showReview(); else await moveTo(next, true);
  }

  async function pauseSession(problem) {
    if (busy || screen !== 'session' || state.phase === 'paused') return;
    var phase = state.phase;
    ++generation; stopClock(); busy = true;
    if (state.typed && phase === 'response') state.answers[current().key] = answer.value;
    await stopMedia();
    if (phase === 'response' && !problem) {
      if (!state.completed.includes(current().key)) state.completed.push(current().key);
      if (state.typed) state.durations[current().key] = state.phaseElapsed;
    }
    state.resumePhase = phase === 'preparation' ? 'preparation' : 'prompt';
    state.phase = 'paused'; state.pauses += 1; busy = false;
    renderPhase(); renderNavigation(); saveDraft();
    if (!problem) notify(phase === 'response' ? 'Your response was saved. Resume continues with the next question.' : 'Session paused. The timers will resume when you continue.');
  }

  async function resume() {
    if (busy) return;
    notify('');
    if (promptBlocked) {
      promptBlocked = false;
      if (current().part === 2) beginPreparation(); else await startAnswer();
      return;
    }
    if (state.resumePhase === 'preparation' && state.phaseRemaining > 0) {
      state.phase = 'preparation'; renderPhase(); startClock(); saveDraft(); return;
    }
    if (state.completed.includes(current().key)) {
      var next = rows.findIndex(function (q, i) { return i > state.current && !state.completed.includes(q.key); });
      if (next < 0) { await showReview(); return; }
      await moveTo(next, true);
    } else await moveTo(state.current, true);
  }

  async function showReview() {
    if (busy) return;
    var phase = state.phase, token = ++generation;
    stopClock(); busy = true;
    if (state.typed && phase === 'response') state.answers[current().key] = answer.value;
    await stopMedia();
    if (token !== generation) return;
    if (phase === 'response' && (state.answers[current().key].trim() || clips.has(current().key))) {
      if (!state.completed.includes(current().key)) state.completed.push(current().key);
    }
    state.phase = 'review'; busy = false; saveDraft(); activeScreen('review');
    await renderReview(token);
    if (token === generation && screen === 'review') el('review-heading').focus({preventScroll: true});
  }

  function textNode(tag, text, className) {
    var node = document.createElement(tag); node.textContent = text;
    if (className) node.className = className;
    return node;
  }
  async function renderReview(token) {
    el('review-list').replaceChildren();
    var spoken = rows.filter(function (q) { return clips.has(q.key); }).length;
    var withText = rows.filter(function (q) { return state.answers[q.key].trim(); }).length;
    el('review-summary').textContent = 'Parts ' + state.parts.join(' + ') + ' · ' + state.completed.length + ' of ' + rows.length + ' responses finished · ' + spoken + ' recordings available · ' + Flow.formatTime(state.elapsed) + ' used.';
    el('continue').hidden = state.completed.length === rows.length || (state.durationSeconds > 0 && state.elapsed >= state.durationSeconds);
    el('submit-note').textContent = withText ? 'Check that your transcripts match what you said. Your audio files stay on this device.' : 'There is no transcript yet. You can save the sitting and add transcripts later; AI language feedback needs text.';
    for (var i = 0; i < rows.length; i += 1) {
      if (token !== generation || screen !== 'review') return;
      var q = rows[i];
      var card = document.createElement('section'); card.className = 'speaking-review-item';
      card.classList.toggle('is-flagged', state.flagged.includes(q.key));
      var top = document.createElement('div'); top.className = 'speaking-review-question-heading';
      top.append(textNode('span', 'PART ' + q.part + (q.part === 2 ? ' · LONG TURN' : ' · QUESTION ' + q.ordinal)),
        textNode('small', state.flagged.includes(q.key) ? '★ Flagged for review' : state.completed.includes(q.key) ? 'Completed' : 'Not completed'));
      card.append(top, textNode('h3', q.prompt));
      if (q.part === 2) {
        var bullets = document.createElement('ul');
        q.bullets.forEach(function (bullet) { bullets.append(textNode('li', bullet)); });
        card.append(bullets, textNode('p', q.closing, 'speaking-small'));
      }
      var audioRow = document.createElement('div'); audioRow.className = 'speaking-review-audio';
      var clip = clips.get(q.key);
      if (clip && recorder) {
        var audio = document.createElement('audio'); audio.controls = true; audio.preload = 'metadata';
        audio.setAttribute('aria-label', 'Recording for Part ' + q.part + ', question ' + q.ordinal);
        try { audio.src = await recorder.objectURL(q.key); } catch (_) {}
        if (token !== generation || screen !== 'review') return;
        var download = document.createElement('button'); download.type = 'button'; download.className = 'button button-ghost';
        download.textContent = 'Download audio';
        download.addEventListener('click', (function (key) { return function () { recorder.download(key).catch(function () { notify('The recording could not be downloaded. Try the audio player’s download menu.', true); }); }; })(q.key));
        audioRow.append(audio, download, textNode('small', Flow.formatTime(clip.durationSeconds || 0), 'speaking-small'));
        if (clip.saved === false) audioRow.append(textNode('p', 'Not saved in browser storage. Download this recording before leaving.', 'speaking-small'));
      } else audioRow.append(textNode('p', missingClips.has(q.key) ? 'The latest recording was not saved and cannot be restored. An older recording has not been substituted.' : 'No recording is available on this device.', 'speaking-review-empty'));
      if (!simulation) {
        var redo = document.createElement('button'); redo.type = 'button'; redo.className = 'button button-ghost'; redo.textContent = clip ? 'Re-record' : 'Practise this answer';
        redo.addEventListener('click', (function (index) { return function () { state.completed = state.completed.filter(function (key) { return key !== rows[index].key; }); moveTo(index, false); }; })(i));
        audioRow.append(redo);
      }
      card.append(audioRow);
      var label = document.createElement('label'); label.htmlFor = 'review-' + q.key;
      label.textContent = 'Your transcript';
      var field = document.createElement('textarea'); field.id = label.htmlFor; field.rows = q.part === 2 ? 6 : 3;
      field.maxLength = 16000; field.value = state.answers[q.key] || ''; field.placeholder = 'Type or correct the transcript of your answer.';
      field.addEventListener('input', (function (key) { return function (event) { state.answers[key] = event.target.value; saveDraft(); }; })(q.key));
      card.append(label, field); el('review-list').append(card);
    }
  }

  function fillSubmission() {
    var arrays = Flow.answerArrays(config, state.answers), fields = el('answer-fields'); fields.replaceChildren();
    function add(name, value) { var input = document.createElement('input'); input.type = 'hidden'; input.name = name; input.value = value; fields.append(input); }
    arrays.part1.forEach(function (text) { add('part1_answer', text); });
    add('part2_answer', arrays.part2);
    arrays.part3.forEach(function (text) { add('part3_answer', text); });
    document.getElementById('time-used').value = String(Math.max(0, Math.round(state.elapsed)));
    el('parts-field').value = state.parts.join(',');
    el('limit-field').value = String(state.durationSeconds);
    el('session-id').value = state.sessionId;
    el('notes-field').value = state.notes;
    var manifest = rows.map(function (q) { return clips.has(q.key) ? clipMetadata(clips.get(q.key)) : state.clipMeta[q.key]; }).filter(Boolean);
    el('recording-manifest').value = JSON.stringify(manifest);
  }

  el('mic-test').addEventListener('click', checkMicrophone);
  el('voice-preview').addEventListener('click', async function () {
    if (busy || (recorder && ['recording', 'requesting', 'testing'].includes(recorder.state))) return;
    stopPlayback(); soundConfirm.checked = false; soundConfirm.disabled = true;
    el('voice-preview').disabled = true;
    var outcome = await say('Hello. I am your virtual examiner. Check that you can hear this clearly before we begin.');
    el('voice-preview').disabled = !voices.length;
    if (outcome === 'ended') {
      soundConfirm.disabled = false;
      el('voice-status').textContent = 'Sound check complete. Confirm above that you heard the examiner clearly.';
    } else if (outcome === 'error') el('voice-status').textContent = 'Sound playback did not finish. Check your speaker volume or use the written prompts.';
  });
  voiceSelect.addEventListener('change', function () {
    soundConfirm.checked = false; soundConfirm.disabled = true;
    try { localStorage.setItem('ielts-speaking-examiner-voice', voiceSelect.value); } catch (_) {}
  });
  volume.addEventListener('input', function () {
    state.volume = Number(volume.value); soundConfirm.checked = false; soundConfirm.disabled = true;
  });
  readPrompts.addEventListener('change', function () { if (!readPrompts.checked) cancelSpeech(); });
  typed.addEventListener('change', function () {
    el('typed-note').hidden = !typed.checked; state.typed = typed.checked;
  });
  el('begin').addEventListener('click', function () { begin(false); });
  el('resume-button').addEventListener('click', function () { begin(true); });
  el('review-saved').addEventListener('click', async function () { if (!requireAppliedSelection()) return; await ensureRecorder(); await showReview(); });
  el('use-typed').addEventListener('click', async function () {
    if (busy || state.phase !== 'paused') return;
    typed.checked = true; state.typed = true; microphoneBlocked = false;
    state.handsFree = false;
    el('typed-note').hidden = false; notify('Text practice enabled. Your voice is not being assessed.');
    await resume();
  });
  primary.addEventListener('click', async function () {
    if (busy) return;
    if (state.phase === 'response') await finishAnswer();
    else if (state.phase === 'preparation') await startAnswer();
    else if (state.phase === 'paused') await resume();
    else if (state.phase === 'prompt') {
      ++generation; cancelSpeech();
      if (current().part === 2) beginPreparation(); else await startAnswer();
    }
  });
  el('repeat').addEventListener('click', async function () {
    if (busy || state.phase === 'response') return;
    var phase = state.phase, wasRunning = running, token = ++generation;
    stopClock(); stopPlayback(); busy = true; renderPhase();
    var q = current();
    var outcome = await say(q.prompt + (q.bullets.length ? ' You should say: ' + q.bullets.join('. ') + '. ' + q.closing : ''));
    if (token !== generation) return;
    busy = false; state.phase = phase; renderPhase();
    if (outcome === 'error') notify('The examiner audio could not play. The written question is available above.', true);
    if (wasRunning && phase === 'preparation') startClock();
  });
  pauseButton.addEventListener('click', function () { if (state.phase === 'paused') resume(); else pauseSession(false); });
  el('open-review').addEventListener('click', showReview);
  el('flag').addEventListener('click', function () {
    var key = current().key;
    state.flagged = state.flagged.includes(key) ? state.flagged.filter(function (item) { return item !== key; }) : state.flagged.concat(key);
    renderQuestion(false); saveDraft();
  });
  answer.addEventListener('input', function () { state.answers[current().key] = answer.value; saveDraft(); });
  el('notes').addEventListener('input', function () { state.notes = el('notes').value; saveDraft(); });
  el('continue').addEventListener('click', function () {
    var next = rows.findIndex(function (q) { return !state.completed.includes(q.key); });
    if (next >= 0) moveTo(next, true);
  });
  el('download-transcript').addEventListener('click', function () {
    var blob = new Blob([Flow.exportText(config, state, rows)], {type: 'text/plain;charset=utf-8'});
    var url = URL.createObjectURL(blob), link = document.createElement('a');
    link.href = url; link.download = 'speaking-' + config.testId + '-transcript.txt'; link.click();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  });
  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    if (submitted || busy) return;
    if (!rows.some(function (q) { return state.answers[q.key].trim() || clips.has(q.key); })) {
      notify('Record or type at least one answer before saving this sitting.', true); return;
    }
    submitted = true; stopClock(); await stopMedia(); fillSubmission();
    state.phase = 'submitted'; saveDraft();
    el('submit').disabled = true; el('submit').textContent = 'Saving your sitting…';
    form.submit();
  });

  var clock = setInterval(function () {
    syncTime();
    if (screen !== 'session') return;
    renderClocks();
    if (busy || !running) return;
    if (state.durationSeconds > 0 && state.elapsed >= state.durationSeconds) {
      notify('The sitting’s time limit has ended. Review and save your answers.');
      showReview(); return;
    }
    if (simulation && current().part !== 2 && state.partRemaining[current().part] <= 0 && !(state.phase === 'response' && state.handsFree)) { nextPart(); return; }
    if (state.phase === 'preparation' && state.phaseRemaining <= 0) { startAnswer(); return; }
    if (state.phase === 'response' && (current().part === 2 || simulation && !state.handsFree) && state.phaseRemaining <= 0) { finishAnswer('time'); return; }
    if (state.phase === 'response' && state.handsFree && !state.typed) {
      var now = Date.now(), sinceStart = now - answerStartedAt, sinceFrame = now - lastVadAt;
      if (sinceFrame > 1800) {
        meterUnavailable=true;
        vadStatus('Checking','Voice monitoring stopped receiving audio. Checking the microphone…');
        if(sinceFrame>5000){
          notify('The voice detector stopped receiving microphone frames. Your captured audio is kept. Resume to retry this question.',true);
          pauseSession(true);return;
        }
      }
      if(sinceStart>=10000&&(!activity||!activity.hasSpeech)&&!noSpeechWarned){
        noSpeechWarned=true;
        if(!meterUnavailable)vadStatus('Waiting','No clear speech yet. Speak clearly when ready, or use Finish answer.');
      }
      // Initial silence is not a completed answer. Never count wall time
      // without captured PCM as silence; wait for actual frames or pause safely.
    }
    if (Date.now() - lastSaved > 5000) { saveDraft(); lastSaved = Date.now(); }
  }, 250);
  document.addEventListener('visibilitychange', function () {
    if (document.hidden && screen === 'session' && running && !busy) {
      notify('Session paused because the browser was hidden. Resume to retry the current question.');
      pauseSession(true);
    }
  });
  window.addEventListener('beforeunload', function (event) {
    syncTime();
    if (screen === 'session') saveDraft();
    if (recorder && ['recording', 'requesting', 'stopping'].includes(recorder.state)) {
      event.preventDefault(); event.returnValue = '';
    }
  });
  window.addEventListener('pagehide', function () {
    ++generation; stopClock(); cancelSpeech();
    if (screen === 'session') {
      if (state.phase !== 'paused') state.resumePhase = state.phase === 'preparation' ? 'preparation' : 'prompt';
      state.phase = 'paused'; saveDraft();
    }
    if (recorder) recorder.release();
    if (micSampleURL) URL.revokeObjectURL(micSampleURL);
    clearInterval(clock);
  });
  window.addEventListener('pageshow', function (event) {
    if (event.persisted) window.location.reload();
  });
  if (speechSupported) {
    if (synth.addEventListener) synth.addEventListener('voiceschanged', loadVoices);
    else synth.onvoiceschanged = loadVoices;
  }
  loadVoices();
  ensureRecorder().then(configureSupport).catch(function () {
    typed.checked = true; el('typed-note').hidden = false;
    notify('Recording setup is unavailable. Typed practice remains available.', true);
  });
  renderNavigation(); renderClocks();
})();
