/* Display preferences and local annotations; independent of answers and timers. */
(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root && root.document) {
    root.IELTSExamTools = api;
    if (root.document.readyState === "loading") {
      root.document.addEventListener("DOMContentLoaded", function () { api.init(root); });
    } else api.init(root);
  }
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";

  function normaliseRanges(ranges, length) {
    if (!Array.isArray(ranges) || !Number.isInteger(length) || length < 0) return [];
    var sorted = ranges.slice(0, 1000).filter(function (range) {
      return Array.isArray(range) && range.length === 2 &&
        Number.isInteger(range[0]) && Number.isInteger(range[1]) &&
        range[0] >= 0 && range[1] <= length && range[0] < range[1];
    }).map(function (range) { return [range[0], range[1]]; })
      .sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    var merged = [];
    sorted.forEach(function (range) {
      var previous = merged[merged.length - 1];
      if (previous && range[0] <= previous[1]) previous[1] = Math.max(previous[1], range[1]);
      else if (merged.length < 100) merged.push(range);
    });
    return merged;
  }

  function textSegments(text, ranges) {
    var segments = [], offset = 0;
    normaliseRanges(ranges, text.length).forEach(function (range) {
      if (range[0] > offset) segments.push({ text: text.slice(offset, range[0]), highlight: false });
      segments.push({ text: text.slice(range[0], range[1]), highlight: true, start: range[0], end: range[1] });
      offset = range[1];
    });
    if (offset < text.length) segments.push({ text: text.slice(offset), highlight: false });
    return segments;
  }

  function cleanWorkspace(raw, paragraphs, questionIds) {
    var clean = { version: 1, flags: [], highlights: Object.create(null), notes: "" };
    if (!raw || typeof raw !== "object" || raw.version !== 1) return clean;
    var allowed = new Set(questionIds);
    if (Array.isArray(raw.flags)) {
      clean.flags = Array.from(new Set(raw.flags.filter(function (id) {
        return typeof id === "string" && allowed.has(id);
      })));
    }
    if (raw.highlights && typeof raw.highlights === "object") {
      paragraphs.forEach(function (text, key) {
        if (!Object.prototype.hasOwnProperty.call(raw.highlights, key)) return;
        var item = raw.highlights[key];
        // Offsets only belong to the exact source text the learner highlighted.
        if (!item || item.text !== text) return;
        var ranges = normaliseRanges(item.ranges, text.length);
        if (ranges.length) clean.highlights[key] = { text: text, ranges: ranges };
      });
    }
    if (typeof raw.notes === "string") clean.notes = raw.notes.slice(0, 20000);
    return clean;
  }

  function plainTextLayout(element) {
    var text = "", breaks = [], safe = true;
    Array.from(element.childNodes).forEach(function (node) {
      if (node.nodeType === 3) text += node.textContent;
      else if (node.nodeType === 1 && node.tagName === "BR") breaks.push(text.length);
      else safe = false;
    });
    return safe ? { text: text, breaks: breaks } : null;
  }

  function renderParagraph(doc, element, text, ranges, onRemove, breakOffsets) {
    var fragment = doc.createDocumentFragment();
    var offset = 0, breakIndex = 0;
    var breaks = (Array.isArray(breakOffsets) ? breakOffsets : []).filter(function (value) {
      return Number.isInteger(value) && value >= 0 && value <= text.length;
    }).sort(function (a, b) { return a - b; });
    function appendText(parent, segment) {
      var end = offset + segment.text.length, cursor = offset;
      while (breakIndex < breaks.length && breaks[breakIndex] <= end) {
        var boundary = breaks[breakIndex++];
        if (boundary > cursor) parent.appendChild(doc.createTextNode(text.slice(cursor, boundary)));
        parent.appendChild(doc.createElement("br"));
        cursor = boundary;
      }
      if (cursor < end) parent.appendChild(doc.createTextNode(text.slice(cursor, end)));
      offset = end;
    }
    textSegments(text, ranges).forEach(function (segment) {
      if (!segment.highlight) {
        appendText(fragment, segment);
        return;
      }
      var mark = doc.createElement("mark");
      mark.className = "exam-highlight";
      mark.tabIndex = 0;
      mark.setAttribute("role", "button");
      mark.setAttribute("aria-label", "Remove highlight: " + segment.text.slice(0, 100));
      mark.title = "Remove this highlight";
      appendText(mark, segment);
      mark.addEventListener("click", function () {
        var selection = doc.defaultView && doc.defaultView.getSelection();
        if (selection && !selection.isCollapsed) return;
        onRemove(segment.start, segment.end, false);
      });
      mark.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          onRemove(segment.start, segment.end, true);
        }
      });
      fragment.appendChild(mark);
    });
    while (breakIndex++ < breaks.length) fragment.appendChild(doc.createElement("br"));
    // No passage or stored note is interpreted as HTML.
    element.replaceChildren(fragment);
  }

  function init(win) {
    var doc = win.document, body = doc.body;
    var toolbar = doc.querySelector("[data-exam-tools]");
    if (!toolbar || toolbar.dataset.toolsReady === "true") return;
    toolbar.dataset.toolsReady = "true";
    body.classList.add("exam-tools-ready");
    var status = toolbar.querySelector("[data-exam-tools-status]");
    function announce(message, error) {
      if (!status) return;
      status.textContent = message;
      status.dataset.error = error ? "true" : "false";
      status.hidden = false;
    }
    function read(key) {
      if (!key) return null;
      try { return JSON.parse(win.localStorage.getItem(key) || "null"); }
      catch (error) { return null; }
    }
    function store(key, value) {
      if (!key) return false;
      try { win.localStorage.setItem(key, JSON.stringify(value)); return true; }
      catch (error) {
        announce("Changes work for this visit, but this browser could not save your exam tools.", true);
        return false;
      }
    }

    var font = toolbar.querySelector("[data-exam-font]");
    var focus = toolbar.querySelector("[data-exam-focus]");
    var fullscreen = toolbar.querySelector("[data-exam-fullscreen]");
    var preferenceKey = toolbar.dataset.preferencesKey;
    var preferences = read(preferenceKey) || {};
    var fontSize = ["small", "normal", "large"].indexOf(preferences.font) !== -1 ? preferences.font : "normal";
    var focusMode = preferences.focus === true;
    function measureChrome() {
      var chrome = doc.querySelector(".test-chrome");
      body.style.setProperty("--exam-chrome-offset", (chrome ? Math.ceil(chrome.getBoundingClientRect().height) : 0) + "px");
      body.style.setProperty("--exam-tools-height", Math.ceil(toolbar.getBoundingClientRect().height) + "px");
    }
    function applyDisplay() {
      body.dataset.examFont = fontSize;
      body.classList.toggle("exam-focus", focusMode);
      if (font) font.value = fontSize;
      if (focus) {
        focus.setAttribute("aria-pressed", String(focusMode));
        focus.textContent = focusMode ? "Exit focus mode" : "Focus mode";
      }
      measureChrome();
    }
    applyDisplay();
    if (font) font.addEventListener("change", function () {
      fontSize = ["small", "normal", "large"].indexOf(font.value) !== -1 ? font.value : "normal";
      applyDisplay();
      store(preferenceKey, { font: fontSize, focus: focusMode });
    });
    if (focus) focus.addEventListener("click", function () {
      focusMode = !focusMode;
      applyDisplay();
      store(preferenceKey, { font: fontSize, focus: focusMode });
    });
    if (win.ResizeObserver) {
      var resizeObserver = new win.ResizeObserver(measureChrome);
      resizeObserver.observe(toolbar);
      var chrome = doc.querySelector(".test-chrome");
      if (chrome) resizeObserver.observe(chrome);
    }
    win.addEventListener("resize", measureChrome);

    if (fullscreen) {
      var requestFullscreen = doc.documentElement.requestFullscreen || doc.documentElement.webkitRequestFullscreen;
      var exitFullscreen = doc.exitFullscreen || doc.webkitExitFullscreen;
      function inFullscreen() { return !!(doc.fullscreenElement || doc.webkitFullscreenElement); }
      function syncFullscreen() {
        var active = inFullscreen();
        fullscreen.setAttribute("aria-pressed", String(active));
        fullscreen.textContent = active ? "Exit full screen" : "Full screen";
        measureChrome();
      }
      if (!requestFullscreen || !exitFullscreen) {
        fullscreen.disabled = true;
        fullscreen.title = "Full screen is not available in this browser. Focus mode remains available.";
      } else {
        fullscreen.addEventListener("click", function () {
          try {
            var operation = inFullscreen() ? exitFullscreen.call(doc) : requestFullscreen.call(doc.documentElement);
            Promise.resolve(operation).then(syncFullscreen).catch(function () {
              syncFullscreen();
              announce("This browser could not enter full screen. You can still use Focus mode.", true);
            });
          } catch (error) {
            syncFullscreen();
            announce("Full screen is unavailable here. You can still use Focus mode.", true);
          }
        });
        doc.addEventListener("fullscreenchange", syncFullscreen);
        doc.addEventListener("webkitfullscreenchange", syncFullscreen);
        syncFullscreen();
      }
    }

    var form = doc.querySelector("[data-exam-workspace-key]");
    var workspaceKey = form && form.dataset.examWorkspaceKey;
    var paragraphElements = new Map(), paragraphText = new Map(), paragraphBreaks = new Map();
    function registerSource(element, key) {
      if (element.closest("input, textarea, select, button, [contenteditable], .diagram, svg")) return;
      var layout = plainTextLayout(element);
      if (!layout) return;
      element.dataset.highlightKey = key;
      paragraphElements.set(key, element);
      paragraphText.set(key, layout.text);
      paragraphBreaks.set(key, layout.breaks);
    }
    doc.querySelectorAll("[data-passage-text]").forEach(function (element) {
      var key = element.dataset.passagePart + ":" + element.dataset.passageParagraph;
      registerSource(element, key);
    });
    doc.querySelectorAll("[data-highlight-source]").forEach(function (element) {
      var key = element.dataset.highlightSource;
      if (element.hasAttribute("data-highlight-paragraphs")) {
        // Each prompt paragraph remains separate; <br> positions are preserved.
        element.querySelectorAll("p").forEach(function (paragraph, index) {
          registerSource(paragraph, key + ":p" + index);
        });
      } else registerSource(element, key);
    });
    var questionElements = new Map();
    doc.querySelectorAll(".question[data-number]").forEach(function (element) {
      questionElements.set(element.dataset.number, element);
    });
    var state = cleanWorkspace(read(workspaceKey), paragraphText, Array.from(questionElements.keys()));
    var flags = new Set(state.flags);
    function saveWorkspace() {
      state.flags = Array.from(flags);
      return store(workspaceKey, state);
    }
    var nextFlag = toolbar.querySelector("[data-next-flag]");
    var clearFlags = toolbar.querySelector("[data-clear-flags]");
    var flagCount = toolbar.querySelector("[data-flag-count]");
    var lastFlag = null;
    function refreshFlags() {
      questionElements.forEach(function (question, number) {
        var flagged = flags.has(number);
        question.classList.toggle("review-flagged", flagged);
        var button = question.querySelector("[data-flag-for]");
        if (button) {
          button.setAttribute("aria-pressed", String(flagged));
          button.setAttribute("aria-label", (flagged ? "Unflag" : "Flag") + " question " + number + " for review");
          var label = button.querySelector("[data-flag-label]");
          if (label) label.textContent = flagged ? "Flagged for review" : "Flag for review";
        }
      });
      doc.querySelectorAll("[data-chip]").forEach(function (chip) {
        var flagged = flags.has(chip.dataset.chip);
        chip.classList.toggle("flagged", flagged);
        chip.setAttribute("aria-label", "Question " + chip.dataset.chip + (flagged ? ", flagged for review" : ""));
      });
      if (flagCount) flagCount.textContent = "(" + flags.size + ")";
      if (nextFlag) nextFlag.disabled = flags.size === 0;
      if (clearFlags) clearFlags.disabled = flags.size === 0;
    }
    doc.querySelectorAll("[data-flag-for]").forEach(function (button) {
      button.addEventListener("click", function () {
        var number = button.dataset.flagFor;
        if (!questionElements.has(number)) return;
        if (flags.has(number)) flags.delete(number); else flags.add(number);
        refreshFlags();
        saveWorkspace();
      });
    });
    if (nextFlag) nextFlag.addEventListener("click", function () {
      var ordered = Array.from(questionElements.keys()).filter(function (number) { return flags.has(number); });
      if (!ordered.length) return;
      var next = ordered[(ordered.indexOf(lastFlag) + 1) % ordered.length];
      lastFlag = next;
      var question = questionElements.get(next);
      var reduceMotion = win.matchMedia && win.matchMedia("(prefers-reduced-motion: reduce)").matches;
      question.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
      question.focus({ preventScroll: true });
    });
    if (clearFlags) clearFlags.addEventListener("click", function () {
      flags.clear();
      lastFlag = null;
      refreshFlags();
      if (saveWorkspace()) announce("Review flags cleared.");
    });
    refreshFlags();

    var highlightButton = toolbar.querySelector("[data-highlight-selection]");
    var clearHighlights = toolbar.querySelector("[data-clear-highlights]");
    var selectionSnapshot = null;
    function updateHighlightControls() {
      if (clearHighlights) clearHighlights.disabled = Object.keys(state.highlights).length === 0;
    }
    function drawParagraph(key) {
      var element = paragraphElements.get(key), text = paragraphText.get(key);
      var item = state.highlights[key];
      renderParagraph(doc, element, text, item ? item.ranges : [], function (start, end, keyboard) {
        var current = state.highlights[key];
        if (!current) return;
        current.ranges = current.ranges.filter(function (range) { return range[0] !== start || range[1] !== end; });
        if (!current.ranges.length) delete state.highlights[key];
        drawParagraph(key);
        updateHighlightControls();
        if (saveWorkspace()) announce("Highlight removed.");
        if (keyboard) {
          element.tabIndex = -1;
          element.focus({ preventScroll: true });
        }
      }, paragraphBreaks.get(key));
    }
    paragraphElements.forEach(function (element, key) {
      if (state.highlights[key]) drawParagraph(key);
    });
    function selectedParagraph(node) {
      var element = node && (node.nodeType === 1 ? node : node.parentElement);
      return element && element.closest ? element.closest("[data-highlight-key]") : null;
    }
    function readSelection() {
      selectionSnapshot = null;
      if (!highlightButton) return;
      highlightButton.disabled = true;
      var selection = win.getSelection();
      if (!selection || selection.isCollapsed || selection.rangeCount !== 1) return;
      var range = selection.getRangeAt(0);
      var paragraph = selectedParagraph(range.startContainer);
      if (!paragraph || paragraph !== selectedParagraph(range.endContainer)) return;
      var key = paragraph.dataset.highlightKey;
      if (!paragraphText.has(key) || paragraph.textContent !== paragraphText.get(key)) return;
      try {
        var before = doc.createRange();
        before.selectNodeContents(paragraph);
        before.setEnd(range.startContainer, range.startOffset);
        var start = before.toString().length;
        before.setEnd(range.endContainer, range.endOffset);
        var end = before.toString().length;
        if (start < end) {
          selectionSnapshot = { key: key, start: start, end: end };
          highlightButton.disabled = false;
        }
      } catch (error) { /* Selection moved while the browser was reading it. */ }
    }
    if (highlightButton) {
      doc.addEventListener("selectionchange", readSelection);
      highlightButton.addEventListener("mousedown", function (event) {
        if (selectionSnapshot) event.preventDefault();
      });
      highlightButton.addEventListener("click", function () {
        var selected = selectionSnapshot;
        if (!selected) return;
        var text = paragraphText.get(selected.key);
        if (paragraphElements.get(selected.key).textContent !== text) return;
        var existing = state.highlights[selected.key];
        var ranges = normaliseRanges((existing ? existing.ranges : []).concat([[selected.start, selected.end]]), text.length);
        state.highlights[selected.key] = { text: text, ranges: ranges };
        win.getSelection().removeAllRanges();
        selectionSnapshot = null;
        highlightButton.disabled = true;
        drawParagraph(selected.key);
        updateHighlightControls();
        if (saveWorkspace()) announce("Highlight saved. Select the highlight to remove it.");
      });
    }
    if (clearHighlights) clearHighlights.addEventListener("click", function () {
      var keys = Object.keys(state.highlights);
      state.highlights = Object.create(null);
      keys.forEach(drawParagraph);
      selectionSnapshot = null;
      if (highlightButton) highlightButton.disabled = true;
      updateHighlightControls();
      if (saveWorkspace()) announce("Highlights cleared.");
    });
    updateHighlightControls();

    var notesButton = toolbar.querySelector("[data-tools-notes]");
    var notesPanel = doc.getElementById("exam-planning-notes");
    var notesText = doc.querySelector("[data-tools-notes-text]");
    var closeNotes = doc.querySelector("[data-tools-notes-close]");
    if (notesButton && notesPanel && notesText && closeNotes) {
      notesText.value = state.notes;
      function setNotesOpen(open) {
        notesPanel.hidden = !open;
        notesButton.setAttribute("aria-expanded", String(open));
        if (open) notesText.focus(); else notesButton.focus();
      }
      notesButton.addEventListener("click", function () { setNotesOpen(notesPanel.hidden); });
      closeNotes.addEventListener("click", function () { setNotesOpen(false); });
      notesPanel.addEventListener("keydown", function (event) {
        if (event.key === "Escape") { setNotesOpen(false); event.stopPropagation(); }
      });
      notesText.addEventListener("input", function () {
        state.notes = notesText.value.slice(0, 20000);
        saveWorkspace();
      });
    }
  }

  return { init: init, normaliseRanges: normaliseRanges, textSegments: textSegments,
    cleanWorkspace: cleanWorkspace, renderParagraph: renderParagraph, plainTextLayout: plainTextLayout };
});
