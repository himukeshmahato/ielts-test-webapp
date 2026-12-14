(function (root) {
  'use strict';
  // A failed replacement must never reveal an older recording as the new one.
  function matchingClip(expected, actual) {
    return !!(expected && actual && expected.saved === true && actual.saved === true &&
      expected.updatedAt && expected.updatedAt === actual.updatedAt &&
      Number(expected.size) > 0 && Number(expected.size) === Number(actual.size) &&
      expected.questionKey === actual.questionKey && actual.blob);
  }
  root.IELTSSpeakingResults = {matchingClip: matchingClip};
  var configElement = root.document.getElementById('speaking-recordings');
  if (!configElement || !root.IELTSSpeakingRecorder) return;
  var config;
  try { config = JSON.parse(configElement.textContent); } catch (error) { return; }
  if (!config.sessionKey || !Array.isArray(config.clips)) return;
  var recorder = root.IELTSSpeakingRecorder.create({sessionKey: config.sessionKey});
  config.clips.forEach(function (expected) {
    var card = Array.from(root.document.querySelectorAll('[data-recording-key]')).find(function (node) {
      return node.dataset.recordingKey === expected.questionKey;
    });
    if (!card) return;
    var status = card.querySelector('[data-recording-status]');
    if (!expected.saved) {
      status.textContent = 'This recording was not saved by the browser. Only a copy downloaded during the sitting can be replayed.';
      return;
    }
    recorder.getClip(expected.questionKey).then(function (clip) {
      if (!matchingClip(expected, clip)) {
        status.textContent = 'This recording is unavailable here. Use the browser and profile where you took this sitting, or your downloaded copy.';
        return;
      }
      return recorder.objectURL(expected.questionKey).then(function (url) {
        if (!url) return;
        var player = card.querySelector('audio');
        player.src = url; player.hidden = false;
        var download = card.querySelector('[data-recording-download]');
        download.hidden = false;
        download.addEventListener('click', function () { recorder.download(expected.questionKey, 'speaking-' + expected.questionKey); });
        status.textContent = 'Saved in this browser · ' + Math.round(expected.durationSeconds) + ' seconds. Download a copy to keep it.';
      });
    }).catch(function () { status.textContent = 'This browser could not load the recording. Your saved transcript is still available below.'; });
  });
  var form = root.document.getElementById('speaking-feedback-form');
  if (form) form.addEventListener('submit', function () {
    var button = form.querySelector('[data-feedback-submit]');
    button.disabled = true; button.textContent = 'Saving transcript and requesting feedback…';
  });
})(window);
