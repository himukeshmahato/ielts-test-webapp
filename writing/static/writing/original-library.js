(function () {
  'use strict';
  var modal = document.getElementById('start-modal');
  if (!modal) return;
  var form = document.getElementById('start-form');
  var box = document.getElementById('parts-box');
  var partsFieldset = document.getElementById('parts-fieldset');
  var opener;
  function close() { modal.hidden = true; if (opener) opener.focus(); }
  document.querySelectorAll('[data-start-test]').forEach(function (button) {
    button.addEventListener('click', function () {
      opener = button;
      form.action = button.dataset.url;
      document.getElementById('start-modal-title').textContent = button.dataset.title;
      box.replaceChildren();
      partsFieldset.hidden = button.dataset.skill === 'speaking';
      for (var i = 1; i <= Number(button.dataset.parts); i++) {
        var label = document.createElement('label'); label.className = 'check-row';
        var input = document.createElement('input'); input.type = 'checkbox'; input.value = i; input.checked = true;
        label.append(input, document.createTextNode(' Part ' + i)); box.append(label);
      }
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
      var focusable = Array.from(modal.querySelectorAll('input,button,select,a')).filter(function (el) { return !el.disabled && el.offsetParent !== null; });
      var first = focusable[0], last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  });
  form.addEventListener('submit', function (event) {
    var checked = Array.from(box.querySelectorAll('input:checked')).map(function (el) { return el.value; });
    if (!partsFieldset.hidden && !checked.length) { event.preventDefault(); document.getElementById('parts-error').hidden = false; return; }
    var old = form.querySelector('input[name="parts"]'); if (old) old.remove();
    var hidden = document.createElement('input'); hidden.type = 'hidden'; hidden.name = 'parts'; hidden.value = checked.join(','); form.append(hidden);
  });
})();
