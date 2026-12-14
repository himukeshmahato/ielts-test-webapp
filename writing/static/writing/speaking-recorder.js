/* Speaking recordings stay on this device. No audio upload or automatic
   microphone request occurs here. Browser speech recognition is opt-in. */
(function (root) {
  'use strict';
  var databasePromise = null, levelContext = null;
  // Reuse a context unlocked by the setup button's actual click. Creating a
  // fresh AudioContext after each async microphone request can leave it
  // suspended by browser autoplay rules even while MediaRecorder works.
  function prepareLevels() {
    var Context = root.AudioContext || root.webkitAudioContext;
    if (!Context) return Promise.resolve(false);
    try {
      if (!levelContext || levelContext.state === 'closed') levelContext = new Context();
      var context = levelContext;
      if (context.state === 'suspended' || context.state === 'interrupted')
        return Promise.resolve(context.resume()).then(function () { return context.state === 'running'; }).catch(function () { return false; });
      return Promise.resolve(context.state === 'running');
    } catch (_) { return Promise.resolve(false); }
  }
  var DATABASE = 'ielts-speaking-recordings-v1';
  var STORE = 'clips';
  var MIME_TYPES = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4'];

  function database() {
    if (databasePromise) return databasePromise;
    databasePromise = new Promise(function (resolve, reject) {
      if (!root.indexedDB) { reject(new Error('Browser recording storage is unavailable.')); return; }
      var request, unavailable = false, openTimeout;
      openTimeout = root.setTimeout(function () { unavailable = true; reject(new Error('Recording storage did not open in time.')); }, 1200);
      try { request = root.indexedDB.open(DATABASE, 1); }
      catch (error) { root.clearTimeout(openTimeout); reject(error); return; }
      request.onupgradeneeded = function () {
        var db = request.result;
        if (!db.objectStoreNames.contains(STORE)) {
          var store = db.createObjectStore(STORE, {keyPath: 'id'});
          store.createIndex('sessionKey', 'sessionKey', {unique: false});
        }
      };
      request.onerror = function () { root.clearTimeout(openTimeout); unavailable = true; reject(request.error || new Error('Recording storage could not open.')); };
      request.onblocked = function () { root.clearTimeout(openTimeout); unavailable = true; reject(new Error('Close other practice tabs and try recording storage again.')); };
      request.onsuccess = function () {
        var db = request.result; root.clearTimeout(openTimeout);
        if (unavailable) { db.close(); return; }
        db.onversionchange = function () { db.close(); databasePromise = null; };
        resolve(db);
      };
    }).catch(function (error) { databasePromise = null; throw error; });
    return databasePromise;
  }

  function transaction(mode, operation) {
    return database().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx, request, value, timeout;
        try { tx = db.transaction(STORE, mode); request = operation(tx.objectStore(STORE)); }
        catch (error) { reject(error); return; }
        if (request) {
          request.onsuccess = function () { value = request.result; };
          request.onerror = function () { reject(request.error || new Error('Recording storage failed.')); };
        }
        // A successful put request is not a durable save until its entire
        // transaction commits (e.g. a quota failure can still abort it).
        timeout = root.setTimeout(function () { try { tx.abort(); } catch (_) {} reject(new Error('Recording storage timed out.')); }, 1200);
        tx.oncomplete = function () { root.clearTimeout(timeout); resolve(value); };
        tx.onabort = tx.onerror = function () { root.clearTimeout(timeout); reject(tx.error || new Error('Recording storage was not saved.')); };
      });
    });
  }

  function now() { return root.performance && root.performance.now ? root.performance.now() : Date.now(); }
  function stopTracks(stream) {
    if (stream && stream.getTracks) stream.getTracks().forEach(function (track) { try { track.stop(); } catch (_) {} });
  }
  function recordingError(error) {
    var name = error && error.name;
    if (name === 'NotAllowedError' || name === 'SecurityError') return ['microphone-denied', 'Microphone permission was not granted. Allow access in your browser or use transcript practice.'];
    if (name === 'NotFoundError' || name === 'DevicesNotFoundError') return ['microphone-missing', 'No microphone was found. Connect one and try again.'];
    if (name === 'NotReadableError' || name === 'TrackStartError') return ['microphone-busy', 'The microphone could not be opened. Check whether another app is using it.'];
    return ['recording-error', 'Audio recording could not start or was interrupted. Your existing answers remain available.'];
  }
  function chooseRecorder(stream) {
    var Constructor = root.MediaRecorder;
    var candidates = MIME_TYPES.filter(function (type) {
      return typeof Constructor.isTypeSupported === 'function' && Constructor.isTypeSupported(type);
    });
    for (var i = 0; i < candidates.length; i += 1) {
      try { return new Constructor(stream, {mimeType: candidates[i], audioBitsPerSecond: 64000}); }
      catch (_) { /* Try the next supported format or the browser default. */ }
    }
    return new Constructor(stream);
  }

  function create(options) {
    options = options || {};
    var sessionKey = String(options.sessionKey || '');
    if (!sessionKey || sessionKey.length > 250) throw new Error('A scoped recording session key is required.');
    var memory = new Map(), urls = new Map();
    var active = null, generation = 0, released = false, state = 'idle', calibratedDevice = '';
    var Recognition = root.SpeechRecognition || root.webkitSpeechRecognition;

    function emit(name, value) {
      if (typeof options[name] === 'function') {
        try { options[name](value); } catch (_) { /* UI errors must not strand the microphone. */ }
      }
    }
    function setState(value, run, message) {
      state = value;
      emit('onState', {state: value, questionKey: run ? run.questionKey : null, message: message || ''});
    }
    function report(code, message, error) { emit('onError', {code: code, message: message, error: error}); }
    function supported() {
      return {
        recording: !!(root.navigator && root.navigator.mediaDevices && root.navigator.mediaDevices.getUserMedia && root.MediaRecorder),
        transcription: !!Recognition,
        storage: !!root.indexedDB,
        levels: !!(root.AudioContext || root.webkitAudioContext),
        vad: !!(root.IELTSSpeakingVAD && root.IELTSSpeakingVAD.supported()),
      };
    }
    function key(questionKey) { return JSON.stringify([sessionKey, String(questionKey)]); }
    function revoke(questionKey) {
      if (urls.has(questionKey)) { root.URL.revokeObjectURL(urls.get(questionKey)); urls.delete(questionKey); }
    }
    function storageWarning(error) {
      report('storage-unavailable', 'This recording is available now but could not be saved in this browser. Download it before leaving this page.', error);
    }
    function storeClip(clip) {
      var record = Object.assign({}, clip, {id: key(clip.questionKey), sessionKey: sessionKey});
      delete record.saved;
      return transaction('readwrite', function (store) { return store.put(record); }).then(function () {
        clip.saved = true;
        return clip;
      }).catch(function (error) {
        clip.saved = false; storageWarning(error); return clip;
      });
    }
    function meter(run) {
      var Context = root.AudioContext || root.webkitAudioContext;
      if (!Context) return;
      try {
        if (!levelContext || levelContext.state === 'closed') levelContext = new Context();
        var context = levelContext;
        var analyser = context.createAnalyser(); analyser.fftSize = 1024;
        var input = context.createMediaStreamSource(run.stream); input.connect(analyser);
        var floats = new Float32Array(analyser.fftSize), bytes = new Uint8Array(analyser.fftSize);
        run.meter = {context: context, analyser: analyser, input: input, timer: null};
        prepareLevels();
        var missed = 0;
        function draw() {
          if (!run.meter || run.finished || run.stopRequested || active !== run) return;
          if (context.state && context.state !== 'running') {
            if (++missed === 10) emit('onLevelStatus', {available: false, message: 'Audio level detection is suspended. Finish answer remains available.'});
            return;
          }
          if (missed >= 10) emit('onLevelStatus', {available: true});
          missed = 0;
          try {
            var sum = 0, i, n;
            if (typeof analyser.getFloatTimeDomainData === 'function') {
              analyser.getFloatTimeDomainData(floats);
              for (i = 0; i < floats.length; i++) { n = floats[i]; sum += n * n; }
              emit('onLevel', Math.min(1, Math.sqrt(sum / floats.length) * 3));
            } else {
              analyser.getByteTimeDomainData(bytes);
              for (i = 0; i < bytes.length; i++) { n = (bytes[i] - 128) / 128; sum += n * n; }
              emit('onLevel', Math.min(1, Math.sqrt(sum / bytes.length) * 3));
            }
          } catch (_) { emit('onLevelStatus', {available: false, message: 'Microphone level detection is unavailable. Use Finish answer.'}); }
        }
        run.meter.timer = root.setInterval(draw, 80);
      } catch (_) { emit('onLevelStatus', {available: false, message: 'Microphone level detection could not start. Use Finish answer.'}); }
    }
    function cleanupMeter(run) {
      if (!run.meter) return;
      var m = run.meter; run.meter = null;
      if (m.timer !== null) root.clearInterval(m.timer);
      try { m.input.disconnect(); m.analyser.disconnect(); } catch (_) {}
      // The shared context remains unlocked, with no microphone attached.
      emit('onLevel', 0);
    }
    async function attachVad(run) {
      var api = root.IELTSSpeakingVAD;
      if (!api || !api.supported() || !(await prepareLevels())) return false;
      var handle, abandoned = false, timeout;
      var gate = run.kind === 'test' ? null : api.noiseGate(run.settings.noiseProfile);
      try {
        handle = await Promise.race([
          api.attach(levelContext, run.stream, function (frame) {
            if (active !== run || !run.startedAt || run.finished || run.stopRequested) return;
            run.vadFrames += 1;
            var detected = {voice: false, noise: false};
            if (run.kind === 'test' && run.vadFrames <= 50) {
              run.noiseFrames.push(frame.features);
              if (frame.voice) run.quietVoiceFrames += 1;
              if (run.vadFrames === 50) {
                run.noiseProfile = api.noiseProfile(run.noiseFrames, []);
                gate = api.noiseGate(run.noiseProfile);
              }
            } else if (gate) {
              detected = gate.process(frame.features, frame.voice);
              if (run.kind === 'test' && detected.voice) {
                run.speechFrames += 1;
                run.speechFeatures.push(frame.features);
              }
            }
            if (run.vadFrames % 4 === 0) emit('onLevel', frame.level);
            emit('onVadFrame', {questionKey: run.questionKey, voice: detected.voice,
              noise: detected.noise, rawVoice: frame.voice,
              durationMs: frame.durationMs, kind: run.kind});
          }, function (error) {
            if (active !== run || run.finished || run.stopRequested) return;
            run.vadFailed = true;
            emit('onLevelStatus', {available: false, message: 'Voice detector stopped. Your recording is safe; retry this question.'});
          }).then(function (value) {
            if (abandoned || run.finished || run.stopRequested || active !== run) { value.close(); return null; }
            return value;
          }),
          new Promise(function (resolve) { timeout = root.setTimeout(function () { abandoned = true; resolve(null); }, 6000); })
        ]);
      } catch (_) { abandoned = true; return false; }
      finally { root.clearTimeout(timeout); }
      if (!handle) return false;
      run.vad = handle;
      return true;
    }
    function cleanupStream(run) {
      if (run.vad) { run.vad.close(); run.vad = null; }
      cleanupMeter(run);
      if (run.stream && run.stream.getTracks) run.stream.getTracks().forEach(function (track) {
        if (track.removeEventListener && run.trackEnded) track.removeEventListener('ended', run.trackEnded);
      });
      stopTracks(run.stream);
    }
    function transcript(run, recognitionState) {
      var finalParts = Array.from(run.finalSegments.keys()).sort(function (a, b) { return a - b; }).map(function (i) { return run.finalSegments.get(i); });
      run.finalText = [run.completedText, finalParts.join(' ')].join(' ').trim();
      var interim = Array.from(run.interimSegments.keys()).sort(function (a, b) { return a - b; }).map(function (i) { return run.interimSegments.get(i); }).join(' ').trim();
      emit('onTranscript', {questionKey: run.questionKey, finalText: run.finalText, interimText: interim, recognitionState: recognitionState});
    }
    function finishRecognitionWait(run) {
      if (run.recognitionTimeout) root.clearTimeout(run.recognitionTimeout);
      run.recognitionTimeout = null;
      if (run.resolveRecognition) { run.resolveRecognition(); run.resolveRecognition = null; }
    }
    function startRecognition(run) {
      if (!run.settings.transcription) { transcript(run, 'off'); return; }
      if (!Recognition) { transcript(run, 'unsupported'); return; }
      if (run.finished || run.stopRequested || active !== run) return;
      var recognition;
      try { recognition = new Recognition(); }
      catch (error) { report('transcription-unavailable', 'Live transcription is unavailable. Audio recording still works; you can type a transcript later.', error); return; }
      run.recognition = recognition;
      run.recognitionActive = true;
      run.finalSegments = new Map(); run.interimSegments = new Map();
      recognition.lang = run.settings.language || 'en-GB';
      recognition.continuous = true; recognition.interimResults = true;
      recognition.onstart = function () { if (!run.finished && run.recognition === recognition) transcript(run, 'listening'); };
      var lastInterim = '';
      function signal(kind) {
        if (!run.finished && !run.stopRequested && run.recognition === recognition) {
          emit('onSpeech', {questionKey: run.questionKey, kind: kind});
        }
      }
      recognition.onspeechstart = function () { signal('start'); };
      recognition.onspeechend = function () { signal('end'); };
      recognition.onresult = function (event) {
        if (run.finished || run.recognition !== recognition) return;
        for (var i = event.resultIndex; i < event.results.length; i += 1) {
          var result = event.results[i], text = result[0] && result[0].transcript ? result[0].transcript.trim() : '';
          if (text && result.isFinal && !run.finalSegments.has(i)) signal('final');
          if (result.isFinal) { run.finalSegments.set(i, text); run.interimSegments.delete(i); }
          else if (!run.finalSegments.has(i)) run.interimSegments.set(i, text);
        }
        var interim = Array.from(run.interimSegments.values()).join(' ').trim();
        if (interim && interim !== lastInterim) signal('words');
        lastInterim = interim;
        transcript(run, run.stopRequested ? 'finishing' : 'listening');
      };
      recognition.onerror = function (event) {
        if (run.finished || run.recognition !== recognition) return;
        if (event.error === 'aborted' && run.stopRequested) return;
        if (event.error !== 'no-speech') {
          run.recognitionFailed = true;
          report('transcription-unavailable', 'Live transcription stopped. The audio recording continues; review or type the transcript before submitting.', event.error);
        }
        transcript(run, event.error === 'no-speech' ? 'no-speech' : 'unavailable');
      };
      recognition.onend = function () {
        if (run.recognition !== recognition) return;
        transcript(run, 'ended');
        run.completedText = run.finalText;
        run.finalSegments.clear(); run.interimSegments.clear();
        run.recognitionActive = false;
        finishRecognitionWait(run);
        // Some browsers end recognition after silence even with continuous
        // mode. Resume a few times while the same answer is still recording.
        if (!run.finished && !run.stopRequested && !run.recognitionFailed && active === run && run.recognitionRestarts < 3) {
          run.recognitionRestarts += 1;
          run.recognitionRestart = root.setTimeout(function () { startRecognition(run); }, 250);
        }
      };
      try { recognition.start(); }
      catch (error) {
        run.recognitionActive = false; run.recognitionFailed = true;
        report('transcription-unavailable', 'Live transcription could not start. You can still record audio and enter your transcript.', error);
        transcript(run, 'unavailable');
      }
    }
    function stopRecognition(run) {
      root.clearTimeout(run.recognitionRestart);
      if (!run.recognition || !run.recognitionActive) return Promise.resolve();
      if (run.recognitionWait) return run.recognitionWait;
      run.recognitionWait = new Promise(function (resolve) {
        run.resolveRecognition = resolve;
        // stop() asks the recogniser to deliver the final words; abort()
        // would discard them. A bounded fallback handles broken browsers.
        run.recognitionTimeout = root.setTimeout(function () {
          try { run.recognition.abort(); } catch (_) {}
          run.recognitionActive = false; finishRecognitionWait(run);
        }, 1500);
        try { run.recognition.stop(); }
        catch (_) { run.recognitionActive = false; finishRecognitionWait(run); }
      });
      return run.recognitionWait;
    }
    function settleStarted(run, result, error) {
      if (run.startSettled) return;
      run.startSettled = true; root.clearTimeout(run.startTimeout);
      if (error) run.rejectStarted(error); else run.resolveStarted(result);
    }
    function newRun(questionKey, settings, kind) {
      var run = {
        questionKey: questionKey, settings: settings || {}, kind: kind || 'record', stream: null, recorder: null,
        chunks: [], startedAt: null, startedMonotonic: null, stoppedMonotonic: null,
        cancelled: false, finished: false, stopRequested: false, finalising: false,
        finalText: '', completedText: '', finalSegments: new Map(), interimSegments: new Map(),
        recognition: null, recognitionActive: false, recognitionRestarts: 0, recognitionFailed: false,
        vad: null, vadFrames: 0, speechFrames: 0, quietVoiceFrames: 0, vadFailed: false,
        noiseFrames: [], speechFeatures: [], noiseProfile: null,
      };
      run.started = new Promise(function (resolve, reject) { run.resolveStarted = resolve; run.rejectStarted = reject; });
      run.finishedPromise = new Promise(function (resolve) { run.resolveFinished = resolve; });
      return run;
    }
    function completeRun(run, value) {
      run.finished = true; root.clearTimeout(run.stopTimeout); root.clearTimeout(run.testTimeout);
      cleanupStream(run);
      if (active === run) { active = null; setState(released ? 'closed' : 'idle', run); }
      run.resolveFinished(value);
    }
    function finalise(run) {
      if (run.finalising || run.finished) return run.finishedPromise;
      run.finalising = true; run.stopRequested = true;
      if (run.stoppedMonotonic === null) run.stoppedMonotonic = now();
      cleanupStream(run);
      stopRecognition(run).then(function () {
        var mimeType = run.recorder && run.recorder.mimeType || (run.chunks[0] && run.chunks[0].type) || 'audio/webm';
        var blob = new root.Blob(run.chunks, {type: mimeType});
        var duration = Math.max(0, Math.round((run.stoppedMonotonic - (run.startedMonotonic === null ? run.stoppedMonotonic : run.startedMonotonic)) / 10) / 100);
        if (run.kind === 'test') {
          // Preflight audio is returned directly for local playback. It is
          // never added to the answer collection or persistent storage.
          var sample = run.testCompleted && blob.size ? {working: true, blob: blob, mimeType: mimeType, durationSeconds: duration,
            vad: {frames: run.vadFrames, quietVoice: run.quietVoiceFrames, speechFrames: run.speechFrames, failed: run.vadFailed,
              profile: root.IELTSSpeakingVAD ? root.IELTSSpeakingVAD.noiseProfile(run.noiseFrames, run.speechFeatures) : null}} : null;
          settleStarted(run, sample); completeRun(run, sample); return sample;
        }
        if (!run.startSettled) settleStarted(run, null);
        if (!blob.size) {
          report('empty-recording', 'No usable audio was captured. The previous recording, if any, has been kept.');
          completeRun(run, null); return null;
        }
        var clip = {
          questionKey: run.questionKey, blob: blob, mimeType: mimeType, size: blob.size,
          durationSeconds: duration,
          createdAt: run.startedAt || new Date().toISOString(), updatedAt: new Date().toISOString(),
          finalText: run.finalText, saved: false,
        };
        return storeClip(clip).then(function (saved) {
          memory.set(run.questionKey, saved); revoke(run.questionKey);
          emit('onClip', saved); completeRun(run, saved); return saved;
        });
      }).catch(function (error) {
        report('recording-error', 'The recording could not be completed. Your previous recording has been kept.', error);
        completeRun(run, null);
      });
      return run.finishedPromise;
    }
    function stopRun(run) {
      if (!run || run.finished) return Promise.resolve(null);
      if (run.stopRequested) return run.finishedPromise;
      run.stopRequested = true; run.stoppedMonotonic = now();
      root.clearTimeout(run.testTimeout);
      if (!run.recorder) {
        run.cancelled = true; settleStarted(run, null); completeRun(run, null);
        return run.finishedPromise;
      }
      setState('stopping', run);
      stopRecognition(run);
      // Recorder stop emits its final dataavailable event before onstop.
      try {
        if (run.recorder.state !== 'inactive') run.recorder.stop();
        else if (!run.startedAt) finalise(run);
      } catch (_) { finalise(run); }
      run.stopTimeout = root.setTimeout(function () {
        if (!run.finished && !run.finalising) {
          report('recording-interrupted', 'Audio capture did not finish normally. Any captured audio has been kept for review.');
          finalise(run);
        }
      }, 2500);
      return run.finishedPromise;
    }
    function stop() { generation += 1; return stopRun(active); }
    function acquire(run, ticket) {
      var constraints = {echoCancellation: true, noiseSuppression: true, autoGainControl: false, channelCount: 1};
      if (calibratedDevice && run.kind !== 'test') constraints.deviceId = {exact: calibratedDevice};
      root.navigator.mediaDevices.getUserMedia({audio: constraints}).then(async function (stream) {
        if (run.cancelled || released || generation !== ticket || active !== run) { stopTracks(stream); return; }
        run.stream = stream;
        if (run.kind === 'test' && stream.getAudioTracks) {
          var track = stream.getAudioTracks()[0], settings = track && track.getSettings ? track.getSettings() : {};
          calibratedDevice = settings.deviceId || '';
        }
        if (run.kind === 'test' || run.settings.vad) {
          var ready = await attachVad(run);
          if (run.cancelled || released || generation !== ticket || active !== run) { cleanupStream(run); return; }
          if (!ready && run.settings.vad && run.kind !== 'test') {
            var failure = new Error('Continuous voice detection could not start. Retry the microphone check or switch to manual answers.');
            settleStarted(run, null, failure); report('vad-unavailable', failure.message, failure); completeRun(run, null); return;
          }
        }
        try { run.recorder = chooseRecorder(stream); }
        catch (error) {
          cleanupStream(run); settleStarted(run, null, error); completeRun(run, null);
          var failure = recordingError(error); report(failure[0], failure[1], error); return;
        }
        var recorder = run.recorder;
        recorder.ondataavailable = function (event) { if (!run.finished && event.data && event.data.size) run.chunks.push(event.data); };
        recorder.onstart = function () {
          if (run.cancelled || released || active !== run || run.stopRequested) { stopRun(run); return; }
          run.startedAt = new Date().toISOString(); run.startedMonotonic = now();
          root.clearTimeout(run.startTimeout);
          if (!run.vad) meter(run);
          setState(run.kind === 'test' ? 'testing' : 'recording', run);
          if (run.kind === 'test') {
            run.testTimeout = root.setTimeout(function () { run.testCompleted = true; stopRun(run); }, 5000);
          } else {
            startRecognition(run);
            settleStarted(run, {questionKey: run.questionKey, startedAt: run.startedAt, mimeType: recorder.mimeType});
          }
        };
        recorder.onstop = function () { finalise(run); };
        recorder.onerror = function (event) {
          var error = event.error || event; report('recording-interrupted', 'Recording was interrupted. Any captured audio is being saved for review.', error);
          if (!run.startSettled) settleStarted(run, null, error);
          stopRun(run);
        };
        run.trackEnded = function () {
          if (!run.finished && !run.stopRequested) {
            report('microphone-disconnected', 'The microphone disconnected. Any captured audio is being saved.');
            stopRun(run);
          }
        };
        stream.getTracks().forEach(function (track) { if (track.addEventListener) track.addEventListener('ended', run.trackEnded); });
        try {
          run.startTimeout = root.setTimeout(function () {
            if (!run.startSettled) {
              var error = new Error('Audio recording did not start.');
              settleStarted(run, null, error); report('recording-error', error.message, error); stopRun(run);
            }
          }, 5000);
          recorder.start(250);
        } catch (error) {
          settleStarted(run, null, error); cleanupStream(run); completeRun(run, null);
          var failure = recordingError(error); report(failure[0], failure[1], error);
        }
      }).catch(function (error) {
        if (run.cancelled || run.finished || released || generation !== ticket) return;
        var failure = recordingError(error); report(failure[0], failure[1], error);
        settleStarted(run, null, error); completeRun(run, null);
      });
    }
    function begin(questionKey, settings, kind) {
      if (released) return Promise.reject(new Error('This recording session has been closed.'));
      if (!supported().recording) {
        var error = new Error('Audio recording is unavailable in this browser.');
        report('recording-unsupported', error.message + ' Use a supported browser or transcript practice.', error);
        return Promise.reject(error);
      }
      var question = String(questionKey || '');
      if (!question || question.length > 80) return Promise.reject(new Error('A valid question key is required.'));
      var ticket = ++generation;
      return stopRun(active).then(function () {
        if (released || ticket !== generation) return null;
        var run = newRun(question, settings, kind); active = run;
        setState('requesting', run);
        acquire(run, ticket);
        return run.started;
      });
    }
    function start(questionKey, settings) { return begin(questionKey, settings || {}, 'record'); }
    function testMicrophone() { return begin('_microphone-check', {transcription: false}, 'test'); }
    function loadClips() {
      return transaction('readonly', function (store) { return store.index('sessionKey').getAll(sessionKey); }).then(function (records) {
        (records || []).forEach(function (record) {
          if (!memory.has(record.questionKey)) memory.set(record.questionKey, Object.assign({}, record, {saved: true}));
        });
        return Array.from(memory.values());
      }).catch(function (error) {
        report('storage-unavailable', 'Saved audio could not be read from this browser. Transcripts and recordings already open on this page are still available.', error);
        return Array.from(memory.values());
      });
    }
    function getClip(questionKey) {
      questionKey = String(questionKey);
      if (memory.has(questionKey)) return Promise.resolve(memory.get(questionKey));
      return transaction('readonly', function (store) { return store.get(key(questionKey)); }).then(function (record) {
        if (!record) return null;
        var clip = Object.assign({}, record, {saved: true}); memory.set(questionKey, clip); return clip;
      }).catch(function (error) { report('storage-unavailable', 'This browser could not retrieve the saved recording.', error); return null; });
    }
    function removeClip(questionKey) {
      questionKey = String(questionKey);
      if (active && active.questionKey === questionKey) return Promise.reject(new Error('Stop recording before removing this answer.'));
      return transaction('readwrite', function (store) { return store.delete(key(questionKey)); }).then(function () {
        memory.delete(questionKey); revoke(questionKey); return true;
      }).catch(function (error) {
        report('storage-unavailable', 'The saved recording could not be removed. Try again after closing other practice tabs.', error);
        return false;
      });
    }
    function objectURL(questionKey) {
      if (released) return Promise.resolve(null);
      questionKey = String(questionKey);
      if (urls.has(questionKey)) return Promise.resolve(urls.get(questionKey));
      return getClip(questionKey).then(function (clip) {
        if (!clip || !clip.blob) return null;
        var url = root.URL.createObjectURL(clip.blob); urls.set(questionKey, url); return url;
      });
    }
    function download(questionKey, filename) {
      if (released) return Promise.resolve(false);
      return getClip(questionKey).then(function (clip) {
        if (!clip || !clip.blob) return false;
        var extension = /mp4|m4a/i.test(clip.mimeType) ? 'm4a' : /ogg/i.test(clip.mimeType) ? 'ogg' : 'webm';
        var name = String(filename || 'speaking-' + questionKey).replace(/[^a-zA-Z0-9._-]+/g, '-').replace(/\.(webm|m4a|mp4|ogg)$/i, '');
        var url = root.URL.createObjectURL(clip.blob), link = root.document.createElement('a');
        link.href = url; link.download = (name || 'speaking-answer') + '.' + extension;
        root.document.body.appendChild(link); link.click(); link.remove();
        root.setTimeout(function () { root.URL.revokeObjectURL(url); }, 2000);
        return true;
      });
    }
    function release() {
      if (released) return active ? active.finishedPromise : Promise.resolve(null);
      released = true; generation += 1;
      var run = active;
      var finished = stopRun(run);
      if (run) cleanupStream(run);
      urls.forEach(function (url) { root.URL.revokeObjectURL(url); }); urls.clear();
      if (root.removeEventListener) root.removeEventListener('pagehide', pagehide);
      if (!active) setState('closed', null);
      return finished;
    }
    function pagehide() { release(); }
    if (root.addEventListener) root.addEventListener('pagehide', pagehide);
    return {
      supported: supported, testMicrophone: testMicrophone, start: start, stop: stop,
      loadClips: loadClips, getClip: getClip, removeClip: removeClip, objectURL: objectURL,
      download: download, release: release,
      get state() { return state; },
    };
  }
  root.IELTSSpeakingRecorder = {create: create, prepareLevels: prepareLevels};
  if (root.addEventListener) root.addEventListener('pagehide', function () {
    if (levelContext && levelContext.state !== 'closed') { try { Promise.resolve(levelContext.close()).catch(function () {}); } catch (_) {} }
    levelContext = null;
  });
})(window);
