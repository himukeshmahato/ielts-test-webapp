/* Original-bank dictation: client-only answer marking and speech controls. */
(function () {
  "use strict";
  const root = document.getElementById("dictation");
  if (!root) return;
  const sentences = JSON.parse(document.getElementById("dt-sentences").textContent);
  const user = JSON.parse(document.getElementById("dt-user").textContent);
  const get = id => document.getElementById(id);
  const params = new URLSearchParams(location.search);
  const identity = [user, params.get("book") || "1", params.get("test") || "1", params.get("part") || "1", params.get("stage") || "1"].join(":");
  const storageKey = "ielts-dictation-v1:" + identity;
  let progress = {};
  try { progress = JSON.parse(localStorage.getItem(storageKey) || "{}"); } catch (_) { progress = {}; }
  if (!progress || typeof progress !== "object" || Array.isArray(progress)) progress = {};
  let index = 0, mode = "full", revealed = false, usedHint = false;
  let voices = [];
  const words = text => text.match(/[A-Za-z]+(?:['’\-][A-Za-z]+)*|\d+(?:[.,:]\d+)*/g) || [];
  const normalize = text => (text || "").normalize("NFKC").replace(/[’‘]/g, "'").toLowerCase().replace(/[^a-z0-9'\s]/g, " ").replace(/\s+/g, " ").trim();
  const escapeHTML = text => String(text).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const tokens = text => normalize(text).split(" ").filter(Boolean);
  function compare(expected, entered) {
    const a = tokens(expected), b = tokens(entered);
    const grid = Array.from({ length: a.length + 1 }, () => Array(b.length + 1).fill(0));
    for (let i = 0; i <= a.length; i++) grid[i][0] = i;
    for (let j = 0; j <= b.length; j++) grid[0][j] = j;
    for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
      grid[i][j] = a[i - 1] === b[j - 1] ? grid[i - 1][j - 1] :
        1 + Math.min(grid[i - 1][j], grid[i][j - 1], grid[i - 1][j - 1]);
    const total = a.length, distance = grid[a.length][b.length];
    return { correct: distance === 0, total, distance, accuracy: Math.round(100 * (1 - distance / Math.max(total, b.length, 1))) };
  }
  function persist() {
    try { localStorage.setItem(storageKey, JSON.stringify(progress)); } catch (_) {
      get("dt-audio-status").textContent = "Browser storage is unavailable: progress will not persist.";
    }
  }
  const sentence = () => sentences[index];
  const stop = () => { if ("speechSynthesis" in window) speechSynthesis.cancel(); };
  function loadVoices() {
    if (!("speechSynthesis" in window)) return;
    voices = speechSynthesis.getVoices().filter(v => /^en(?:-|$)/i.test(v.lang));
    const current = get("dt-voice").value;
    get("dt-voice").replaceChildren(new Option("Default voice", ""));
    voices.forEach((voice, i) => get("dt-voice").add(new Option(voice.name + " (" + voice.lang + ")", String(i))));
    if ([...get("dt-voice").options].some(o => o.value === current)) get("dt-voice").value = current;
  }
  if ("speechSynthesis" in window) {
    loadVoices();
    if (speechSynthesis.addEventListener) speechSynthesis.addEventListener("voiceschanged", loadVoices);
  }
  function speak() {
    stop();
    if (!("speechSynthesis" in window) || !window.SpeechSynthesisUtterance) {
      get("dt-audio-status").textContent = "This browser has no speech synthesis. Use a current browser with an English voice.";
      return;
    }
    const utterance = new SpeechSynthesisUtterance(sentence().text);
    utterance.lang = "en-GB";
    utterance.rate = Number(get("dt-speed").value) || 1;
    const selection = get("dt-voice").value;
    if (selection !== "" && voices[Number(selection)]) utterance.voice = voices[Number(selection)];
    utterance.onstart = () => { get("dt-audio-status").textContent = "Playing sentence…"; };
    utterance.onend = () => { get("dt-audio-status").textContent = "Playback complete. Replay as often as you need."; };
    utterance.onerror = () => { get("dt-audio-status").textContent = "Playback failed. Select another English voice or check browser speech settings."; };
    speechSynthesis.speak(utterance);
  }
  function gapIndex(ws) {
    const eligible = ws.map((w, i) => ({ w, i })).filter(p => /^[a-z]{4,}$/i.test(p.w));
    if (!eligible.length) return -1;
    return eligible[Math.floor(eligible.length / 2)].i;
  }
  function choices(ws, gap) {
    const target = ws[gap];
    const pool = ["research", "people", "building", "course", "market", "journey", "information", "environment", "station", "important", "materials", "water", "meeting", "project", "different", "recent"];
    const distractors = pool.filter(x => normalize(x) !== normalize(target) && !ws.some(w => normalize(w) === normalize(x)));
    return [target, ...distractors.slice(0, 3)].sort((a,b) => {
      const h = str => Array.from(str).reduce((acc,c) => acc * 31 + c.charCodeAt(0), 17) % 997;
      return h(a) - h(b);
    });
  }
  function blanks(ws, gap) {
    return ws.map((w, i) => i === gap ? "_____" : escapeHTML(w)).join(" ");
  }
  function markDone(correct, accuracy, kind) {
    progress[mode + ":" + index] = { correct, accuracy, kind };
    persist();
    drawProgress();
  }
  function drawProgress() {
    const completed = sentences.filter((_, i) => progress[mode + ":" + i]).length;
    const accurate = sentences.filter((_, i) => progress[mode + ":" + i]?.correct).length;
    get("dt-progress").value = completed;
    get("dt-score").textContent = completed + " checked · " + accurate + " accurate";
    get("dt-counter").textContent = "Sentence " + (index + 1) + " / " + sentences.length;
  }
  function draw() {
    stop();
    revealed = false;
    usedHint = false;
    get("dt-feedback").hidden = true;
    get("dt-feedback").textContent = "";
    get("dt-audio-status").textContent = "Select Listen to hear the sentence.";
    const task = get("dt-task");
    task.replaceChildren();
    const label = document.createElement("label");
    label.className = "dt-task-label";
    const ws = words(sentence().text), gap = gapIndex(ws);
    if (mode === "full") {
      label.textContent = "Type the full sentence";
      const input = document.createElement("textarea");
      input.id = "dt-answer";
      input.rows = 4;
      input.spellcheck = false;
      input.autocomplete = "off";
      input.placeholder = "Listen, then type exactly what you hear…";
      task.append(label, input);
    } else if (mode === "gaps" || mode === "pick") {
      label.textContent = mode === "gaps" ? "Listen and type the missing word" : "Listen and choose the missing word";
      const display = document.createElement("p");
      display.className = "dt-prompt";
      display.innerHTML = blanks(ws, gap);
      task.append(label, display);
      if (gap < 0) {
        task.append(document.createTextNode("This sentence is unsuitable for a gap exercise. Switch to Full sentence."));
      } else if (mode === "gaps") {
        const input = document.createElement("input");
        input.id = "dt-answer";
        input.type = "text";
        input.autocomplete = "off";
        input.spellcheck = false;
        input.placeholder = "Missing word";
        task.append(input);
      } else {
        const area = document.createElement("fieldset");
        area.className = "dt-options";
        const legend = document.createElement("legend");
        legend.textContent = "Choose one answer:";
        area.append(legend);
        choices(ws, gap).forEach((choice, i) => {
          const item = document.createElement("label");
          const radio = document.createElement("input");
          radio.type = "radio"; radio.name = "dt-option"; radio.value = choice;
          item.append(radio, document.createTextNode(" " + String.fromCharCode(65 + i) + ". " + choice));
          area.append(item);
        });
        task.append(area);
      }
    } else {
      label.textContent = "Listen, pause, then repeat the sentence aloud";
      const p = document.createElement("p");
      p.className = "dt-prompt";
      p.textContent = "Repeat naturally, matching stress, linking and rhythm. Check the transcript after trying.";
      task.append(label, p);
    }
    get("dt-check").textContent = mode === "shadow" ? "Reveal for self-review" : "Check answer";
    get("dt-hint").disabled = mode === "shadow";
    get("dt-next").textContent = index === sentences.length - 1 ? "Restart stage ↻" : "Next sentence →";
    drawProgress();
  }
  function answer() {
    if (mode === "pick") return taskChecked();
    return get("dt-answer")?.value || "";
  }
  function taskChecked() {
    return root.querySelector('input[name="dt-option"]:checked')?.value || "";
  }
  function reveal() {
    const reference = sentence().text;
    const box = get("dt-feedback");
    if (mode === "shadow") {
      box.innerHTML = "<h3>Compare with the script</h3><p>" + escapeHTML(reference) + "</p><p>Did you produce every word and match its rhythm? Replay and repeat, then continue.</p>";
      markDone(false, null, "self-review");
    } else {
      const value = answer().trim();
      if (!value) { box.textContent = "Enter an answer first."; box.hidden = false; return; }
      const ws = words(reference), gap = gapIndex(ws);
      const expected = mode === "full" ? reference : ws[gap];
      const result = compare(expected, value);
      const correct = result.correct && !usedHint;
      markDone(correct, result.accuracy, usedHint ? "hint-used" : "checked");
      box.innerHTML = "<h3>" + (result.correct ? "Correct wording" : "Review this sentence") + "</h3><p><strong>Reference:</strong> " + escapeHTML(reference) + "</p><p><strong>Your answer:</strong> " + escapeHTML(value) + "</p><p>Word accuracy: " + result.accuracy + "% (practice comparison, not an IELTS score)." + (usedHint ? " Hint used." : "") + "</p>";
    }
    revealed = true;
    box.hidden = false;
  }
  get("dt-play").addEventListener("click", speak);
  get("dt-repeat").addEventListener("click", speak);
  get("dt-check").addEventListener("click", reveal);
  get("dt-hint").addEventListener("click", () => {
    usedHint = true;
    const ws = words(sentence().text), gap = gapIndex(ws);
    const hint = mode === "full" ? ws.slice(0, 3).join(" ") : ws[gap]?.slice(0, 1) + "…";
    const box = get("dt-feedback");
    box.textContent = "Hint: " + hint;
    box.hidden = false;
  });
  get("dt-next").addEventListener("click", () => { index = (index + 1) % sentences.length; draw(); });
  root.querySelectorAll("[data-method]").forEach(button => button.addEventListener("click", () => {
    mode = button.dataset.method;
    root.querySelectorAll("[data-method]").forEach(item => {
      item.classList.toggle("selected", item === button);
      item.setAttribute("aria-pressed", String(item === button));
    });
    index = 0;
    draw();
  }));
  document.addEventListener("visibilitychange", () => { if (document.hidden) stop(); });
  window.addEventListener("pagehide", stop);
  if (!sentences.length) { get("dt-task").textContent = "No sentences are available."; return; }
  draw();
})();