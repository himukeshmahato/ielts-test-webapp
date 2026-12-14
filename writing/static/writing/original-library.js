(function () {
  'use strict';
  var modal = document.getElementById('start-modal');
  if (!modal) return;
  var form = document.getElementById('start-form');
  var box = document.getElementById('parts-box');
  var partsFieldset = document.getElementById('parts-fieldset');
  var timeFieldset = document.getElementById('practice-time-fieldset');
  var timeSelect = document.getElementById('practice-time-limit');
  var opener, skill;
  function close() { modal.hidden = true; if (opener) opener.focus(); }
  function modeChanged() {
    var simulation = form.querySelector('input[name="mode"]:checked').value === 'simulation';
    timeFieldset.hidden = simulation; timeSelect.disabled = simulation;
    partsFieldset.disabled = false;
    document.getElementById('mode-description').textContent = skill === 'speaking'
      ? (simulation ? 'Choose one, two or all three parts. The timer is adjusted to the selected parts. Review your recordings at the end.' : 'Choose any speaking parts. Preview the examiner voice, check your microphone and review or record answers again.')
      : (simulation ? 'A countdown and answer review after submission. Listening plays once in order.' : 'Replay audio, check answers and use hints as you practise.');
    document.getElementById('practice-time-note').textContent = skill === 'speaking'
      ? 'At the time limit, the sitting moves to review before you submit.'
      : 'With a time limit, answers submit when the countdown ends.';
  }
  form.querySelectorAll('input[name="mode"]').forEach(function (input) { input.addEventListener('change', modeChanged); });
  document.querySelectorAll('[data-start-test]').forEach(function (button) {
    button.addEventListener('click', function () {
      opener = button; skill = button.dataset.skill;
      form.action = button.dataset.url;
      document.getElementById('start-modal-title').textContent = button.dataset.title;
      form.querySelector('input[value="practice"]').checked = true;
      box.replaceChildren();
      if (skill === 'speaking') {
        var selection = document.createElement('select');
        selection.id = 'speaking-library-parts';
        selection.setAttribute('aria-label', 'Choose speaking parts');
        [['1','Part 1 only — Interview'],['2','Part 2 only — Cue card'],['3','Part 3 only — Discussion'],['1,2','Parts 1 + 2'],['1,3','Parts 1 + 3'],['2,3','Parts 2 + 3'],['1,2,3','All three parts']].forEach(function(choice){
          var option = document.createElement('option'); option.value = choice[0]; option.textContent = choice[1];
          selection.append(option);
        });
        selection.value = '1,2,3'; box.append(selection);
      } else for (var i = 1; i <= Number(button.dataset.parts); i++) {
        var label = document.createElement('label'); label.className = 'check-row';
        var input = document.createElement('input'); input.type = 'checkbox'; input.value = i; input.checked = true;
        label.append(input, document.createTextNode(' Part ' + i)); box.append(label);
      }
      timeSelect.replaceChildren(); timeSelect.name = skill === 'speaking' ? 'time_limit_seconds' : 'time_limit_minutes';
      var choices = skill === 'speaking' ? [0, 600, 780] : skill === 'reading' ? [0, 10, 20, 30, 60] : [0, 10, 20, 30];
      choices.forEach(function (value) {
        var option = document.createElement('option'); option.value = value;
        option.textContent = value ? (skill === 'speaking' ? value / 60 : value) + ' minutes' : 'No limit';
        timeSelect.append(option);
      });
      modeChanged();
      document.getElementById('parts-error').hidden = true;
      modal.hidden = false;
      form.querySelector('input[name="mode"]').focus();
    });
  });
  document.getElementById('start-cancel').addEventListener('click', close);
  modal.addEventListener('click', function (event) { if (event.target === modal) close(); });
  document.addEventListener('keydown', function (event) {
    if (modal.hidden) return;
    if (event.key === 'Escape') close();
    if (event.key === 'Tab') {
      var focusable = Array.from(modal.querySelectorAll('input,button,select,a')).filter(function (el) { return !el.matches(':disabled') && el.offsetParent !== null; });
      var first = focusable[0], last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  });
  form.addEventListener('submit', function (event) {
    var selection = box.querySelector('select');
    var checked = selection ? selection.value.split(',').filter(Boolean) : Array.from(box.querySelectorAll('input:checked')).map(function (el) { return el.value; });
    if (!checked.length) { event.preventDefault(); document.getElementById('parts-error').hidden = false; return; }
    var old = form.querySelector('input[name="parts"]'); if (old) old.remove();
    var hidden = document.createElement('input'); hidden.type = 'hidden'; hidden.name = 'parts'; hidden.value = checked.join(','); form.append(hidden);
  });
})();
