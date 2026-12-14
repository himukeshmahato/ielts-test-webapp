/* Deterministic speaking-room rules, shared by the UI and release checks. */
(function (root, factory) {
  'use strict';
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.IELTSSpeakingFlow = api;
})(typeof window === 'undefined' ? this : window, function () {
  'use strict';
  var VERSION = 2;
  var PART_BUDGETS = {1: 270, 2: 180, 3: 300};
  function parts(config) {
    if (config.mode === 'simulation') return [1, 2, 3];
    var chosen = (Array.isArray(config.parts) ? config.parts : []).map(Number)
      .filter(function (part, index, list) { return [1, 2, 3].includes(part) && list.indexOf(part) === index; });
    return chosen.length ? chosen.sort() : [1, 2, 3];
  }
  function questions(config) {
    var chosen = parts(config), rows = [];
    if (chosen.includes(1)) (config.part1 || []).forEach(function (prompt, index) {
      rows.push({key: 'p1-' + index, part: 1, index: index, ordinal: index + 1,
        title: 'Introduction and interview', prompt: String(prompt), bullets: [], closing: ''});
    });
    if (chosen.includes(2) && config.part2) rows.push({key: 'p2', part: 2, index: 0, ordinal: 1,
      title: 'Long turn', prompt: String(config.part2.topic || ''),
      bullets: (config.part2.bullets || []).map(String), closing: String(config.part2.closing || '')});
    if (chosen.includes(3)) (config.part3 || []).forEach(function (prompt, index) {
      rows.push({key: 'p3-' + index, part: 3, index: index, ordinal: index + 1,
        title: 'Discussion', prompt: String(prompt), bullets: [], closing: ''});
    });
    return rows;
  }
  function formatTime(seconds) {
    seconds = Math.max(0, Math.ceil(Number(seconds) || 0));
    return Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
  }
  function responseSeconds(question, remainingSeconds, questionsLeft, simulation) {
    if (question.part === 2) return 120;
    if (!simulation) return 0;
    // Reserve room for upcoming prompts. These windows are rehearsal
    // pacing guides, not official fixed limits for individual questions.
    var left = Math.max(1, Number(questionsLeft) || 1);
    var available = Math.max(0, Number(remainingSeconds) || 0);
    return Math.max(0, Math.min(available,
      Math.max(5, Math.floor((available - 6 * (left - 1)) / left))));
  }
  function percentile(values, fraction) {
    var sorted = (values || []).filter(function (x) { return Number.isFinite(x) && x >= 0; }).sort(function (a, b) { return a - b; });
    return sorted.length ? sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * fraction))] : 0;
  }
  function calibrateLevels(quiet, speaking) {
    // Levels are RMS x 3. Derive the threshold from the actual quiet and
    // speaking samples instead of imposing a floor that excludes soft voices.
    var background = (quiet || []).filter(Number.isFinite);
    var baseline = percentile(background, 0.5), noise = percentile(background, 0.85);
    var speech = percentile(speaking, 0.8);
    var spread = Math.max(0, speech - noise);
    var threshold = Math.max(0.0045, noise + Math.max(0.003, spread * 0.16));
    var voiced = (speaking || []).filter(function (x) { return x >= threshold; }).length;
    return {threshold: threshold, baseline: baseline, noise: noise, speech: speech,
      passed: background.length >= 3 && voiced >= 3 && spread >= 0.006};
  }
  function voiceActivity(previous, level, now, threshold, silenceSeconds) {
    var activity = Object.assign({lastSample: now, lastVoice: now, run: 0, voiced: 0, hasSpeech: false, onset: 0}, previous || {});
    var delta = Math.max(0, Math.min(180, now - activity.lastSample));
    activity.lastSample = now;
    var valid = Number.isFinite(level) && level >= 0;
    var baseGate = Math.max(0.004, Number(threshold) || 0.012);
    // Allow a modest increase in the gate after real speech. This helps
    // distinguish the drop back to steady fan/room noise from continued
    // speech without requiring soft syllables to match a loud peak.
    var previousEnvelope = Number(activity.voiceEnvelope) || 0;
    if (valid && level >= baseGate && activity.run >= 160) {
      activity.voiceEnvelope = Math.max(level, previousEnvelope * Math.exp(-delta / 11000));
    } else activity.voiceEnvelope = previousEnvelope;
    var gate = activity.hasSpeech ? Math.max(baseGate, Math.min(baseGate * 2.5, activity.voiceEnvelope * 0.15)) : baseGate;
    // A small hysteresis lets quieter syllables through after a voice onset.
    // Require sustained activity before updating the silence clock; a click
    // or brief background sound must not reset the countdown.
    var above = valid && level >= (activity.run >= 160 ? gate * 0.78 : gate);
    if (above) {
      activity.run += delta;
      if (activity.run >= 160) {
        activity.lastVoice = now;
        activity.voiced += delta;
        if (activity.voiced >= 240) activity.hasSpeech = true;
      }
    } else {
      activity.run = 0;
    }
    var quietFor = Math.max(0, now - activity.lastVoice);
    var silenceMs = Math.max(2, Number(silenceSeconds) || 3) * 1000;
    activity.remainingSeconds = Math.max(0, Math.ceil((silenceMs - quietFor) / 1000));
    activity.complete = activity.hasSpeech && valid && activity.run < 160 && quietFor >= silenceMs;
    return activity;
  }
  function safeText(value, max) { return typeof value === 'string' ? value.slice(0, max) : ''; }
  function uniqueAllowed(value, allowed) {
    return (Array.isArray(value) ? value : []).filter(function (key, index, list) {
      return allowed.includes(key) && list.indexOf(key) === index;
    });
  }
  function restore(raw, config, rows) {
    if (!raw || raw.version !== VERSION || String(raw.testId) !== String(config.testId) ||
        raw.mode !== config.mode || !/^[a-zA-Z0-9_-]{8,64}$/.test(raw.sessionId || '')) return null;
    var keys = rows.map(function (q) { return q.key; });
    if (JSON.stringify(raw.parts) !== JSON.stringify(parts(config))) return null;
    var answers = {}, sources = {}, durations = {};
    keys.forEach(function (key) {
      answers[key] = safeText((raw.answers || {})[key], 16000);
      sources[key] = (raw.sources || {})[key] === 'recorded' ? 'recorded' : 'typed';
      durations[key] = Math.max(0, Math.min(3600, Number((raw.durations || {})[key]) || 0));
    });
    var remaining = {};
    [1, 2, 3].forEach(function (p) {
      var number = Number((raw.partRemaining || {})[p]);
      remaining[p] = Number.isFinite(number) ? Math.max(0, Math.min(PART_BUDGETS[p], number)) : PART_BUDGETS[p];
    });
    var phase = ['setup', 'prompt', 'preparation', 'response', 'review', 'paused', 'submitted'].includes(raw.phase) ? raw.phase : 'paused';
    return {version: VERSION, testId: config.testId, mode: config.mode,
      parts: parts(config), sessionId: raw.sessionId, answers: answers, sources: sources, durations: durations,
      completed: uniqueAllowed(raw.completed, keys), flagged: uniqueAllowed(raw.flagged, keys),
      current: Math.max(0, Math.min(rows.length - 1, Math.floor(Number(raw.current)) || 0)),
      phase: phase, resumePhase: ['prompt', 'preparation', 'response'].includes(raw.resumePhase) ? raw.resumePhase : 'prompt',
      phaseRemaining: Math.max(0, Math.min(3600, Number(raw.phaseRemaining) || 0)),
      phaseElapsed: Math.max(0, Math.min(3600, Number(raw.phaseElapsed) || 0)),
      partRemaining: remaining, elapsed: Math.max(0, Math.min(86400, Number(raw.elapsed) || 0)),
      durationSeconds: config.mode === 'simulation' ? 780 : ([0, 600, 780].includes(Number(raw.durationSeconds)) ? Number(raw.durationSeconds) : 0),
      notes: safeText(raw.notes, 5000), typed: Boolean(raw.typed),
      handsFree: raw.handsFree === true, silenceSeconds: [3, 5, 7, 10].includes(Number(raw.silenceSeconds)) ? Number(raw.silenceSeconds) : 3,
      volume: Number.isFinite(Number(raw.volume)) ? Math.max(0, Math.min(1, Number(raw.volume))) : 1,
      pauses: Math.max(0, Math.floor(Number(raw.pauses)) || 0), updatedAt: Number(raw.updatedAt) || 0};
  }
  function create(config, rows, sessionId) {
    var answers = {}, sources = {}, durations = {};
    rows.forEach(function (q) { answers[q.key] = ''; sources[q.key] = 'typed'; durations[q.key] = 0; });
    return {version: VERSION, testId: config.testId, mode: config.mode,
      parts: parts(config), sessionId: sessionId, answers: answers, sources: sources,
      durations: durations, completed: [], flagged: [], current: 0, phase: 'setup', resumePhase: 'prompt',
      phaseRemaining: 0, phaseElapsed: 0, partRemaining: {1: 270, 2: 180, 3: 300},
      elapsed: 0, durationSeconds: config.mode === 'simulation' ? 780 : ([0, 600, 780].includes(Number(config.durationSeconds)) ? Number(config.durationSeconds) : 0),
      notes: '', typed: false, handsFree: true, silenceSeconds: 3, volume: 1, pauses: 0, updatedAt: 0};
  }
  function answerArrays(config, answers) {
    return {
      part1: (config.part1 || []).map(function (_, i) { return String(answers['p1-' + i] || ''); }),
      part2: String(answers.p2 || ''),
      part3: (config.part3 || []).map(function (_, i) { return String(answers['p3-' + i] || ''); })
    };
  }
  function exportText(config, draft, rows) {
    var lines = [config.title || 'IELTS speaking practice', draft.mode === 'simulation' ? 'Timed speaking simulation' : 'Speaking practice',
      'Time used: ' + formatTime(draft.elapsed), ''];
    rows.forEach(function (q) {
      lines.push('Part ' + q.part + (q.part === 2 ? '' : ' · Question ' + q.ordinal), q.prompt);
      q.bullets.forEach(function (bullet) { lines.push('- ' + bullet); });
      if (q.closing) lines.push(q.closing);
      lines.push('Your transcript:', draft.answers[q.key] || '(No transcript)', '');
    });
    if (draft.notes) lines.push('Preparation notes:', draft.notes, '');
    lines.push('Recordings are saved separately on the device used for this sitting.');
    return lines.join('\n');
  }
  return {VERSION: VERSION, PART_BUDGETS: PART_BUDGETS, parts: parts, questions: questions,
    formatTime: formatTime, responseSeconds: responseSeconds, calibrateLevels: calibrateLevels, voiceActivity: voiceActivity, create: create, restore: restore,
    answerArrays: answerArrays, exportText: exportText};
});
