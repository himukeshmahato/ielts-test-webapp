"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const tools = require("../static/writing/exam-tools.js");

test("highlight offsets are validated, sorted, and overlapping selections merged", () => {
  const selections = [[8, 12], [2, 5], [4, 9], [-1, 1], [10, 20], [4, 4], [1.5, 3], "0,3", [0, 2]];
  assert.deepEqual(tools.normaliseRanges(selections, 14), [[0, 12]]);
  assert.deepEqual(tools.normaliseRanges(null, 14), []);
  assert.deepEqual(tools.normaliseRanges([[0, 2]], -1), []);
  assert.deepEqual(selections[0], [8, 12], "normalisation does not mutate saved data");
});

test("text segments preserve exact text, punctuation, Unicode, and HTML-looking content", () => {
  const text = 'A 🌱 growing <img src=x onerror="alert(1)"> tree & its shade.';
  const segments = tools.textSegments(text, [[2, 4], [13, 46]]);
  assert.equal(segments.map(segment => segment.text).join(""), text);
  assert.equal(segments[1].text, "🌱");
  assert.equal(segments[1].highlight, true);
  assert.equal(segments.filter(segment => segment.highlight).length, 2);
});

test("annotation restore is scoped to current questions and unchanged paragraph text", () => {
  const paragraphs = new Map([["1:0", "Exact source text"], ["1:1", "A changed source"]]);
  const raw = {
    version: 1, flags: ["2", "2", "3", "99", 2], notes: "An outline",
    highlights: {
      "1:0": { text: "Exact source text", ranges: [[0, 5], [100, 120], [6, 12]] },
      "1:1": { text: "An earlier source", ranges: [[0, 3]] },
      "2:0": { text: "An unrelated passage", ranges: [[0, 3]] }
    }
  };
  const restored = tools.cleanWorkspace(raw, paragraphs, ["1", "2", "3"]);
  assert.deepEqual(restored.flags, ["2", "3"]);
  assert.deepEqual(Object.keys(restored.highlights), ["1:0"]);
  assert.deepEqual(restored.highlights["1:0"].ranges, [[0, 5], [6, 12]]);
  assert.equal(restored.notes, "An outline");
  assert.equal(Object.getPrototypeOf(restored.highlights), null);
});

test("unknown state versions, malformed content, and prototype keys cannot restore annotations", () => {
  const paragraphs = new Map([["1:0", "A sentence"]]);
  const raw = JSON.parse('{"version":1,"flags":["toString"],"highlights":{"__proto__":{"polluted":true},"1:0":{"text":"A sentence","ranges":[[0,100],[1,1]]}},"notes":42}');
  const restored = tools.cleanWorkspace(raw, paragraphs, ["1"]);
  assert.deepEqual(restored.flags, []);
  assert.deepEqual(Object.keys(restored.highlights), []);
  assert.equal(restored.notes, "");
  assert.equal({}.polluted, undefined);
  const wrongVersion = tools.cleanWorkspace({ ...raw, version: 2, notes: "old" }, paragraphs, ["1"]);
  assert.equal(wrongVersion.notes, "");
  assert.equal(tools.cleanWorkspace({ version: 1, notes: "x".repeat(20001) }, paragraphs, []).notes.length, 20000);
});

class SafeNode {
  constructor(kind, text = "") {
    this.kind = kind; this.text = text; this.children = []; this.attributes = {}; this.listeners = {};
    this.nodeType = kind === "text" ? 3 : (kind === "fragment" ? 11 : 1);
    this.tagName = kind.toUpperCase();
  }
  get childNodes() { return this.children; }
  set innerHTML(value) { throw new Error("HTML injection is forbidden"); }
  get textContent() { return this.text + this.children.map(child => child.textContent).join(""); }
  appendChild(child) {
    if (child.kind === "fragment") this.children.push(...child.children);
    else this.children.push(child);
    return child;
  }
  replaceChildren(child) { this.children = []; this.appendChild(child); }
  setAttribute(name, value) { this.attributes[name] = value; }
  addEventListener(name, callback) { this.listeners[name] = callback; }
}

test("highlight rendering uses literal text nodes and supports click/keyboard removal", () => {
  let collapsed = true;
  const doc = {
    createDocumentFragment: () => new SafeNode("fragment"),
    createTextNode: text => new SafeNode("text", text),
    createElement: tag => new SafeNode(tag),
    defaultView: { getSelection: () => ({ isCollapsed: collapsed }) }
  };
  const passage = new SafeNode("span");
  const text = 'Select <script>alert("never")</script> safely.';
  const removals = [];
  tools.renderParagraph(doc, passage, text, [[7, 37]], (...args) => removals.push(args));
  assert.equal(passage.textContent, text);
  assert.deepEqual(passage.children.map(child => child.kind), ["text", "mark", "text"]);
  const mark = passage.children[1];
  assert.equal(mark.children[0].kind, "text");
  assert.equal(mark.attributes.role, "button");
  assert.equal(mark.tabIndex, 0);
  collapsed = false;
  mark.listeners.click();
  assert.equal(removals.length, 0, "selecting across an existing highlight must not remove it");
  collapsed = true;
  mark.listeners.click();
  let prevented = false;
  mark.listeners.keydown({ key: "Enter", preventDefault: () => { prevented = true; } });
  assert.deepEqual(removals, [[7, 37, false], [7, 37, true]]);
  assert.equal(prevented, true);
  tools.renderParagraph(doc, passage, text, [], () => {});
  assert.equal(passage.children.length, 1);
  assert.equal(passage.children[0].kind, "text");
  assert.equal(passage.textContent, text);
});

test("question and writing prompt highlights stay bound to their exact source identifiers", () => {
  const text = "Compare the two proposals.";
  const sources = new Map([["question:1", text], ["writing:1:p0", text], ["writing:1:p1", "Updated instructions."]]);
  const restored = tools.cleanWorkspace({
    version: 1,
    highlights: {
      "question:1": { text, ranges: [[0, 7]] },
      "writing:1:p1": { text: "Older instructions.", ranges: [[0, 5]] },
      "diagram:1": { text, ranges: [[0, 7]] }
    }
  }, sources, []);
  assert.deepEqual(Object.keys(restored.highlights), ["question:1"]);
  assert.equal(restored.highlights["writing:1:p0"], undefined, "identical prompt text does not inherit question highlights");
});

test("prompt layout accepts only literal prose and line breaks, never nested controls or diagram markup", () => {
  const paragraph = new SafeNode("p");
  paragraph.appendChild(new SafeNode("text", "First line"));
  paragraph.appendChild(new SafeNode("br"));
  paragraph.appendChild(new SafeNode("br"));
  paragraph.appendChild(new SafeNode("text", "Second line"));
  assert.deepEqual(tools.plainTextLayout(paragraph), { text: "First lineSecond line", breaks: [10, 10] });
  ["input", "textarea", "select", "button", "svg", "span"].forEach(tag => {
    const unsafe = new SafeNode("p");
    unsafe.appendChild(new SafeNode(tag));
    assert.equal(tools.plainTextLayout(unsafe), null, tag + " must not become a replaceable text source");
  });
});

test("writing highlights and clearing preserve line breaks without interpreting HTML-looking prose", () => {
  const doc = {
    createDocumentFragment: () => new SafeNode("fragment"),
    createTextNode: text => new SafeNode("text", text),
    createElement: tag => new SafeNode(tag)
  };
  const paragraph = new SafeNode("p");
  const text = "Explain <b>this</b> change.";
  const breaks = [0, 8, 8, 18, text.length];
  const visibleText = node => node.kind === "br" ? "\n" : node.text + node.children.map(visibleText).join("");
  const expected = "\n" + text.slice(0, 8) + "\n\n" + text.slice(8, 18) + "\n" + text.slice(18) + "\n";
  tools.renderParagraph(doc, paragraph, text, [[6, 20]], () => {}, breaks);
  assert.equal(paragraph.textContent, text);
  assert.equal(visibleText(paragraph), expected);
  assert.equal(paragraph.children.filter(child => child.kind === "mark").length, 1);
  tools.renderParagraph(doc, paragraph, text, [], () => {}, breaks);
  assert.equal(visibleText(paragraph), expected);
  assert.equal(paragraph.children.filter(child => child.kind === "mark").length, 0);
  assert.equal(paragraph.children.filter(child => child.kind === "b").length, 0);
});
