// Exam page behaviour: countdown timer, live word count, task tabs,
// and autosave (browser localStorage right away, server draft every
// 20 seconds so the writing survives a crash or a server restart).

(function () {
  "use strict";

  var config = document.getElementById("exam-config");
  if (!config) return;

  var durationSeconds = parseInt(config.dataset.durationMinutes, 10) * 60;
  var draftKey = "ielts-draft-" + config.dataset.draftKey;
  var draftUrl = config.dataset.draftUrl;
  var draftMeta = JSON.parse(document.getElementById("draft-meta").textContent);

  var form = document.getElementById("exam-form");
  var timerEl = document.getElementById("timer");
  var statusEl = document.getElementById("autosave-status");
  var attemptIdInput = document.getElementById("attempt-id");
  var timeUsedInput = document.getElementById("time-used");
  var boxes = Array.prototype.slice.call(document.querySelectorAll(".essay-box"));

  var startedAt = Date.now();
  var secondsLeft = durationSeconds;
  var dirty = false;

  function countWords(text) {
    var trimmed = text.trim();
    return trimmed ? trimmed.split(/\s+/).length : 0;
  }

  function boxFor(taskNumber) {
    return boxes.filter(function (b) {
      return b.dataset.taskNumber === String(taskNumber);
    })[0];
  }

  function updateWordCounts() {
    boxes.forEach(function (box) {
      var number = box.dataset.taskNumber;
      var words = countWords(box.value);
      document.getElementById("words-" + number).textContent = words;
      var ok = document.getElementById("words-ok-" + number);
      if (ok) ok.hidden = words < parseInt(box.dataset.minWords, 10);
      var tabWords = document.getElementById("tab-words-" + number);
      if (tabWords) tabWords.textContent = "(" + words + " words)";
    });
  }

  // ---- restore any local draft from a previous visit ----
  try {
    var saved = JSON.parse(localStorage.getItem(draftKey) || "null");
    if (saved) {
      [1, 2].forEach(function (number) {
        var box = boxFor(number);
        if (box && saved["essay_task" + number]) {
          box.value = saved["essay_task" + number];
        }
      });
      if (saved.attempt_id) attemptIdInput.value = saved.attempt_id;
      if (saved.seconds_left) secondsLeft = saved.seconds_left;
      statusEl.textContent = "Draft restored";
    }
  } catch (e) {
    // localStorage unavailable (private mode etc.) - server draft still works.
  }
  updateWordCounts();

  function collectDraft() {
    var draft = {
      attempt_id: attemptIdInput.value || null,
      seconds_left: secondsLeft,
      time_used_seconds: durationSeconds - secondsLeft,
    };
    Object.keys(draftMeta).forEach(function (key) {
      draft[key] = draftMeta[key];
    });
    [1, 2].forEach(function (number) {
      var box = boxFor(number);
      draft["essay_task" + number] = box ? box.value : "";
    });
    return draft;
  }

  function saveLocal() {
    try {
      localStorage.setItem(draftKey, JSON.stringify(collectDraft()));
    } catch (e) { /* ignore */ }
  }

  function csrfToken() {
    var input = form.querySelector("[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  function saveToServer() {
    if (!dirty) return;
    dirty = false;
    statusEl.textContent = "Saving draft...";
    fetch(draftUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken(),
      },
      body: JSON.stringify(collectDraft()),
    })
      .then(function (response) { return response.json(); })
      .then(function (data) {
        if (data.attempt_id) {
          attemptIdInput.value = data.attempt_id;
          saveLocal();
        }
        statusEl.textContent = "Draft saved " + new Date().toLocaleTimeString();
      })
      .catch(function () {
        dirty = true; // try again on the next cycle
        statusEl.textContent = "Autosave failed, will retry";
      });
  }

  boxes.forEach(function (box) {
    box.addEventListener("input", function () {
      dirty = true;
      updateWordCounts();
      saveLocal();
    });
  });
  setInterval(saveToServer, 20000);

  // ---- task tabs (mock tests) ----
  document.querySelectorAll(".tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      document.querySelectorAll(".tab").forEach(function (t) {
        t.classList.toggle("active", t === tab);
      });
      document.querySelectorAll(".exam-task").forEach(function (section) {
        section.hidden = section.id !== tab.dataset.tabTarget;
      });
    });
  });

  // ---- countdown timer ----
  function renderTimer() {
    var minutes = Math.floor(secondsLeft / 60);
    var seconds = secondsLeft % 60;
    timerEl.textContent =
      minutes + ":" + (seconds < 10 ? "0" : "") + seconds;
    timerEl.classList.toggle("low", secondsLeft <= 300);
  }
  renderTimer();

  var timerId = setInterval(function () {
    if (secondsLeft > 0) {
      secondsLeft -= 1;
      renderTimer();
      if (secondsLeft === 0) {
        statusEl.textContent = "Time is up - finish your sentence and submit.";
      }
    }
  }, 1000);

  // ---- submit ----
  form.addEventListener("submit", function (event) {
    var empty = boxes.filter(function (box) {
      return countWords(box.value) === 0;
    });
    var message = empty.length
      ? "One of the tasks is still empty. Submit anyway?"
      : "Submit now for AI marking? You cannot edit after submitting.";
    if (!window.confirm(message)) {
      event.preventDefault();
      return;
    }
    clearInterval(timerId);
    timeUsedInput.value = durationSeconds - secondsLeft;
    // The draft has done its job; clear it so the next attempt is fresh.
    try { localStorage.removeItem(draftKey); } catch (e) { /* ignore */ }
    var button = document.getElementById("submit-button");
    button.disabled = true;
    button.textContent = "Marking... this can take up to a minute";
  });
})();
